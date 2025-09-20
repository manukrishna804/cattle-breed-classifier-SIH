import tensorflow as tf
import numpy as np
import os
import logging
from datetime import datetime
from typing import List, Dict, Any
import asyncio
from pathlib import Path

from database import get_database
from models.model_manager import ModelManager

logger = logging.getLogger(__name__)

class RetrainingService:
    def __init__(self):
        self.is_retraining = False
        self.retraining_progress = 0.0
        self.current_accuracy = 0.0
        self.best_accuracy = 0.0
        self.current_epoch = 0
        self.total_epochs = 5
        
    async def start_retraining(self):
        """Start background retraining process"""
        if self.is_retraining:
            return {"message": "Retraining already in progress"}
        
        self.is_retraining = True
        self.retraining_progress = 0.0
        self.current_epoch = 0
        
        try:
            # Get new training data
            training_data = await self._prepare_training_data()
            
            if len(training_data) < 10:  # Minimum samples needed
                logger.info("Insufficient new data for retraining")
                return {"message": "Insufficient new data for retraining"}
            
            # Load current model
            model_manager = ModelManager()
            await model_manager.load_model()
            
            # Prepare data for training
            X, y = self._prepare_training_arrays(training_data, model_manager.class_names)
            
            # Fine-tune model
            history = await self._fine_tune_model(model_manager.model, X, y)
            
            # Save updated model
            await model_manager.save_model()
            
            # Log retraining completion
            await self._log_retraining_completion(history)
            
            logger.info("Retraining completed successfully")
            return {"message": "Retraining completed successfully"}
            
        except Exception as e:
            logger.error(f"Retraining failed: {e}")
            return {"message": f"Retraining failed: {str(e)}"}
        finally:
            self.is_retraining = False
    
    async def _prepare_training_data(self) -> List[Dict[str, Any]]:
        """Prepare training data from database"""
        db = get_database()
        
        # Get reviewed images with corrections
        reviewed_images = await db.images.find({
            "is_reviewed": True,
            "corrected_breed": {"$ne": None}
        }).to_list(length=None)
        
        return reviewed_images
    
    def _prepare_training_arrays(self, training_data: List[Dict], class_names: List[str]) -> tuple:
        """Prepare training arrays from data"""
        X = []
        y = []
        
        for item in training_data:
            try:
                # Load and preprocess image
                image_path = item["image_path"]
                if image_path.startswith("http"):
                    # Handle URL images
                    import requests
                    from io import BytesIO
                    response = requests.get(image_path)
                    image = tf.keras.preprocessing.image.load_img(
                        BytesIO(response.content), target_size=(224, 224)
                    )
                else:
                    # Handle local images
                    image = tf.keras.preprocessing.image.load_img(
                        image_path, target_size=(224, 224)
                    )
                
                image_array = tf.keras.preprocessing.image.img_to_array(image)
                X.append(image_array)
                
                # One-hot encode label
                label = item["corrected_breed"]
                label_index = class_names.index(label)
                y.append(label_index)
                
            except Exception as e:
                logger.warning(f"Failed to process image {item.get('image_path', 'unknown')}: {e}")
                continue
        
        if len(X) == 0:
            raise ValueError("No valid training images found")
        
        X = np.array(X)
        y = tf.keras.utils.to_categorical(y, num_classes=len(class_names))
        
        return X, y
    
    async def _fine_tune_model(self, model, X, y):
        """Fine-tune the model with new data"""
        # Unfreeze some layers for fine-tuning
        for layer in model.layers[-3:]:
            layer.trainable = True
        
        # Recompile with lower learning rate
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # Train for a few epochs
        epochs = 5
        batch_size = 8
        
        # Split data for validation
        split_idx = int(0.8 * len(X))
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        history = {
            'loss': [],
            'accuracy': [],
            'val_loss': [],
            'val_accuracy': []
        }
        
        for epoch in range(epochs):
            self.current_epoch = epoch + 1
            self.retraining_progress = (epoch + 1) / epochs
            
            # Training
            train_loss, train_acc = self._train_epoch(model, X_train, y_train, batch_size)
            
            # Validation
            val_loss, val_acc = self._validate_epoch(model, X_val, y_val, batch_size)
            
            # Update history
            history['loss'].append(train_loss)
            history['accuracy'].append(train_acc)
            history['val_loss'].append(val_loss)
            history['val_accuracy'].append(val_acc)
            
            # Update current accuracy
            self.current_accuracy = val_acc
            if val_acc > self.best_accuracy:
                self.best_accuracy = val_acc
            
            logger.info(f"Epoch {epoch + 1}/{epochs} - Loss: {train_loss:.4f}, Accuracy: {train_acc:.4f}, Val Loss: {val_loss:.4f}, Val Accuracy: {val_acc:.4f}")
        
        return history
    
    def _train_epoch(self, model, X, y, batch_size):
        """Train for one epoch"""
        total_loss = 0
        total_acc = 0
        num_batches = 0
        
        for i in range(0, len(X), batch_size):
            batch_X = X[i:i+batch_size]
            batch_y = y[i:i+batch_size]
            
            with tf.GradientTape() as tape:
                predictions = model(batch_X, training=True)
                loss = tf.keras.losses.categorical_crossentropy(batch_y, predictions)
                loss = tf.reduce_mean(loss)
            
            gradients = tape.gradient(loss, model.trainable_variables)
            model.optimizer.apply_gradients(zip(gradients, model.trainable_variables))
            
            # Calculate accuracy
            acc = tf.keras.metrics.categorical_accuracy(batch_y, predictions)
            acc = tf.reduce_mean(acc)
            
            total_loss += loss.numpy()
            total_acc += acc.numpy()
            num_batches += 1
        
        return total_loss / num_batches, total_acc / num_batches
    
    def _validate_epoch(self, model, X, y, batch_size):
        """Validate for one epoch"""
        total_loss = 0
        total_acc = 0
        num_batches = 0
        
        for i in range(0, len(X), batch_size):
            batch_X = X[i:i+batch_size]
            batch_y = y[i:i+batch_size]
            
            predictions = model(batch_X, training=False)
            loss = tf.keras.losses.categorical_crossentropy(batch_y, predictions)
            loss = tf.reduce_mean(loss)
            
            # Calculate accuracy
            acc = tf.keras.metrics.categorical_accuracy(batch_y, predictions)
            acc = tf.reduce_mean(acc)
            
            total_loss += loss.numpy()
            total_acc += acc.numpy()
            num_batches += 1
        
        return total_loss / num_batches, total_acc / num_batches
    
    async def _log_retraining_completion(self, history):
        """Log retraining completion to database"""
        db = get_database()
        
        # Log completion
        await db.metrics.insert_one({
            "metric_type": "retraining_complete",
            "timestamp": datetime.utcnow(),
            "accuracy": self.current_accuracy,
            "best_accuracy": self.best_accuracy,
            "progress": 1.0,
            "history": history
        })
        
        # Log accuracy trend
        await db.metrics.insert_one({
            "metric_type": "accuracy",
            "timestamp": datetime.utcnow(),
            "accuracy": self.current_accuracy,
            "epoch": self.current_epoch
        })
    
    def get_retraining_status(self) -> Dict[str, Any]:
        """Get current retraining status"""
        return {
            "is_retraining": self.is_retraining,
            "progress": self.retraining_progress,
            "current_epoch": self.current_epoch,
            "total_epochs": self.total_epochs,
            "current_accuracy": self.current_accuracy,
            "best_accuracy": self.best_accuracy
        }

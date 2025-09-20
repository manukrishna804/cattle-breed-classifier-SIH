#!/usr/bin/env python3
"""
Training script for Indian Cattle Breed Classifier
Supports both initial training and incremental learning
"""

import os
import sys
import argparse
import logging
from pathlib import Path
import json
from datetime import datetime

# Add backend to path
sys.path.append('backend')

import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.models import Sequential
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CattleBreedTrainer:
    def __init__(self, data_dir, num_classes=29, img_size=224, batch_size=32):
        self.data_dir = Path(data_dir)
        self.num_classes = num_classes
        self.img_size = img_size
        self.batch_size = batch_size
        self.model = None
        self.history = None
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
    def create_model(self, pretrained=True):
        """Create EfficientNet-B0 model for cattle breed classification"""
        if pretrained:
            base_model = EfficientNetB0(
                input_shape=(self.img_size, self.img_size, 3),
                include_top=False,
                weights='imagenet'
            )
        else:
            base_model = EfficientNetB0(
                input_shape=(self.img_size, self.img_size, 3),
                include_top=False,
                weights=None
            )
        
        # Freeze base model layers initially
        base_model.trainable = False
        
        # Add custom classification head
        model = Sequential([
            base_model,
            GlobalAveragePooling2D(),
            Dropout(0.2),
            Dense(512, activation='relu'),
            Dropout(0.2),
            Dense(256, activation='relu'),
            Dropout(0.2),
            Dense(self.num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_3_accuracy']
        )
        
        return model
    
    def prepare_data(self, validation_split=0.2):
        """Prepare training and validation data with augmentation"""
        # Data augmentation for training
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.2,
            fill_mode='nearest',
            validation_split=validation_split
        )
        
        # No augmentation for validation
        val_datagen = ImageDataGenerator(
            rescale=1./255,
            validation_split=validation_split
        )
        
        # Training data
        train_generator = train_datagen.flow_from_directory(
            self.data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True
        )
        
        # Validation data
        val_generator = val_datagen.flow_from_directory(
            self.data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False
        )
        
        return train_generator, val_generator
    
    def train(self, epochs=50, fine_tune_epochs=20):
        """Train the model with transfer learning"""
        logger.info("Starting model training...")
        
        # Create model
        self.model = self.create_model(pretrained=True)
        logger.info(f"Model created with {self.model.count_params()} parameters")
        
        # Prepare data
        train_gen, val_gen = self.prepare_data()
        
        # Get class names
        class_names = list(train_gen.class_indices.keys())
        logger.info(f"Found {len(class_names)} classes: {class_names}")
        
        # Save class names
        with open('models/classes.json', 'w') as f:
            json.dump(class_names, f, indent=2)
        
        # Callbacks
        callbacks = [
            ModelCheckpoint(
                'models/best_model.h5',
                monitor='val_accuracy',
                save_best_only=True,
                mode='max',
                verbose=1
            ),
            EarlyStopping(
                monitor='val_accuracy',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        
        # Phase 1: Train only the top layers
        logger.info("Phase 1: Training top layers...")
        self.history = self.model.fit(
            train_gen,
            epochs=epochs,
            validation_data=val_gen,
            callbacks=callbacks,
            verbose=1
        )
        
        # Phase 2: Fine-tune the entire model
        logger.info("Phase 2: Fine-tuning entire model...")
        self.model.layers[0].trainable = True
        
        # Recompile with lower learning rate
        self.model.compile(
            optimizer=Adam(learning_rate=0.0001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_3_accuracy']
        )
        
        # Fine-tune
        fine_tune_history = self.model.fit(
            train_gen,
            epochs=fine_tune_epochs,
            validation_data=val_gen,
            callbacks=callbacks,
            verbose=1
        )
        
        # Combine histories
        for key in self.history.history:
            self.history.history[key].extend(fine_tune_history.history[key])
        
        logger.info("Training completed!")
        return self.history
    
    def evaluate(self, test_data_dir=None):
        """Evaluate the model on test data"""
        if test_data_dir is None:
            test_data_dir = self.data_dir
        
        test_datagen = ImageDataGenerator(rescale=1./255)
        test_generator = test_datagen.flow_from_directory(
            test_data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='categorical',
            shuffle=False
        )
        
        # Load best model
        if os.path.exists('models/best_model.h5'):
            self.model = tf.keras.models.load_model('models/best_model.h5')
        
        # Evaluate
        results = self.model.evaluate(test_generator, verbose=1)
        
        # Predictions for detailed analysis
        predictions = self.model.predict(test_generator)
        predicted_classes = np.argmax(predictions, axis=1)
        true_classes = test_generator.classes
        
        # Classification report
        class_names = list(test_generator.class_indices.keys())
        report = classification_report(
            true_classes, 
            predicted_classes, 
            target_names=class_names,
            output_dict=True
        )
        
        # Save results
        with open('models/evaluation_results.json', 'w') as f:
            json.dump({
                'test_loss': float(results[0]),
                'test_accuracy': float(results[1]),
                'test_top3_accuracy': float(results[2]),
                'classification_report': report
            }, f, indent=2)
        
        logger.info(f"Test Accuracy: {results[1]:.4f}")
        logger.info(f"Test Top-3 Accuracy: {results[2]:.4f}")
        
        return results
    
    def plot_training_history(self):
        """Plot training history"""
        if self.history is None:
            logger.warning("No training history available")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Accuracy
        axes[0, 0].plot(self.history.history['accuracy'], label='Training')
        axes[0, 0].plot(self.history.history['val_accuracy'], label='Validation')
        axes[0, 0].set_title('Model Accuracy')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Accuracy')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Loss
        axes[0, 1].plot(self.history.history['loss'], label='Training')
        axes[0, 1].plot(self.history.history['val_loss'], label='Validation')
        axes[0, 1].set_title('Model Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Top-3 Accuracy
        if 'top_3_accuracy' in self.history.history:
            axes[1, 0].plot(self.history.history['top_3_accuracy'], label='Training')
            axes[1, 0].plot(self.history.history['val_top_3_accuracy'], label='Validation')
            axes[1, 0].set_title('Top-3 Accuracy')
            axes[1, 0].set_xlabel('Epoch')
            axes[1, 0].set_ylabel('Top-3 Accuracy')
            axes[1, 0].legend()
            axes[1, 0].grid(True)
        
        # Learning Rate
        if 'lr' in self.history.history:
            axes[1, 1].plot(self.history.history['lr'])
            axes[1, 1].set_title('Learning Rate')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('Learning Rate')
            axes[1, 1].set_yscale('log')
            axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig('models/training_history.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def save_model_for_production(self):
        """Save model in production format"""
        if self.model is None:
            logger.error("No model to save")
            return
        
        # Save as SavedModel format
        self.model.save('models/cattle_classifier_model')
        
        # Convert to TFLite for mobile deployment
        converter = tf.lite.TFLiteConverter.from_keras_model(self.model)
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        tflite_model = converter.convert()
        
        with open('models/cattle_classifier.tflite', 'wb') as f:
            f.write(tflite_model)
        
        logger.info("Model saved for production deployment")

def main():
    parser = argparse.ArgumentParser(description='Train Indian Cattle Breed Classifier')
    parser.add_argument('--data_dir', type=str, required=True, help='Path to training data directory')
    parser.add_argument('--epochs', type=int, default=50, help='Number of training epochs')
    parser.add_argument('--fine_tune_epochs', type=int, default=20, help='Number of fine-tuning epochs')
    parser.add_argument('--batch_size', type=int, default=32, help='Batch size for training')
    parser.add_argument('--img_size', type=int, default=224, help='Image size for training')
    parser.add_argument('--evaluate', action='store_true', help='Evaluate the model after training')
    parser.add_argument('--test_dir', type=str, help='Path to test data directory')
    
    args = parser.parse_args()
    
    # Create trainer
    trainer = CattleBreedTrainer(
        data_dir=args.data_dir,
        img_size=args.img_size,
        batch_size=args.batch_size
    )
    
    # Train model
    trainer.train(epochs=args.epochs, fine_tune_epochs=args.fine_tune_epochs)
    
    # Plot training history
    trainer.plot_training_history()
    
    # Save model for production
    trainer.save_model_for_production()
    
    # Evaluate if requested
    if args.evaluate:
        trainer.evaluate(args.test_dir)
    
    logger.info("Training pipeline completed successfully!")

if __name__ == '__main__':
    main()



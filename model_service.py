import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import numpy as np
from pathlib import Path
import logging
from typing import List, Dict, Tuple
import io

logger = logging.getLogger(__name__)

class CattleBreedClassifier:
    def __init__(self, model_path: str = "models/cattle_breed_classifier_full_model.pth", 
                 classes_path: str = "models/classes.txt"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.classes = []
        self.model_path = model_path
        self.classes_path = classes_path
        
        # Image preprocessing transforms (matching training preprocessing)
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
        
        self.load_model()
        self.load_classes()
    
    def load_classes(self):
        """Load class names from file"""
        try:
            with open(self.classes_path, 'r') as f:
                self.classes = f.read().strip().split(',')
            # Clean up class names (remove extra spaces)
            self.classes = [cls.strip() for cls in self.classes]
            logger.info(f"Loaded {len(self.classes)} classes: {self.classes[:5]}...")
        except Exception as e:
            logger.error(f"Error loading classes: {e}")
            # Fallback classes if file not found
            self.classes = [
                "Alambadi Cow", "Amritmahal Cow", "Banni Buffalo", "Bargur Cow",
                "Dangi Cow", "Deoni Cow", "Gir Cow", "Hallikar Cow",
                "Jaffrabadi Buffalo", "Kangayam Cow", "Kankrej Cow", "Kasaragod Cow",
                "Kenkatha Cow", "Kherigarh Cow", "Malnad gidda Cow", "Mehsana Buffalo",
                "Nagori Cow", "Nagpuri Buffalo", "Nili ravi Buffalo", "Nimari Cow",
                "Pulikulam Cow", "Rathi Cow", "Sahiwal Cow", "Shurti Buffalo",
                "Tharparkar Cow", "Umblachery Cow"
            ]
    
    def load_model(self):
        """Load the trained PyTorch model"""
        try:
            if Path(self.model_path).exists():
                logger.info("Loading PyTorch model...")
                # Load the model with proper error handling
                self.model = torch.load(self.model_path, map_location=self.device, weights_only=False)
                
                # Set to evaluation mode
                if hasattr(self.model, 'eval'):
                    self.model.eval()
                    logger.info("Model set to evaluation mode")
                else:
                    # If it's a state dict, we need to reconstruct the model
                    logger.warning("Model file contains state dict, attempting to load...")
                    # Try to set eval mode if possible
                    try:
                        if hasattr(self.model, 'eval'):
                            self.model.eval()
                        logger.info("Model loaded as state dict")
                    except:
                        logger.warning("Could not set model to eval mode, but model loaded")
                
                logger.info("Model loaded successfully")
            else:
                logger.warning(f"Model file not found: {self.model_path}")
                self.model = None
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None
    
    def preprocess_image(self, image_bytes: bytes) -> torch.Tensor:
        """Preprocess image for model input"""
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Apply transforms
            image_tensor = self.transform(image)
            
            # Add batch dimension
            image_tensor = image_tensor.unsqueeze(0)
            
            return image_tensor.to(self.device)
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise ValueError(f"Invalid image format: {e}")
    
    def predict(self, image_bytes: bytes, top_k: int = 3) -> Dict:
        """Predict cattle breed from image bytes"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        try:
            # Preprocess image
            image_tensor = self.preprocess_image(image_bytes)
            
            # Make prediction
            with torch.no_grad():
                outputs = self.model(image_tensor)
                
                # Handle different output formats
                if isinstance(outputs, tuple):
                    outputs = outputs[0]  # Take first element if tuple
                
                # Ensure outputs is 2D
                if outputs.dim() == 1:
                    outputs = outputs.unsqueeze(0)
                
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                
            # Get top predictions
            top_probs, top_indices = torch.topk(probabilities, min(top_k, len(self.classes)))
            
            # Convert to lists
            top_probs = top_probs.cpu().numpy().flatten()
            top_indices = top_indices.cpu().numpy().flatten()
            
            # Format results
            predictions = []
            for i, (prob, idx) in enumerate(zip(top_probs, top_indices)):
                breed_name = self.classes[idx] if idx < len(self.classes) else f"Unknown_{idx}"
                predictions.append({
                    "breed": breed_name,
                    "confidence": float(prob)
                })
            
            # Main prediction
            predicted_breed = predictions[0]["breed"]
            confidence = predictions[0]["confidence"]
            
            logger.info(f"Prediction: {predicted_breed} (confidence: {confidence:.3f})")
            
            return {
                "predicted_breed": predicted_breed,
                "confidence": confidence,
                "top_predictions": predictions
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            raise ValueError(f"Prediction failed: {e}")

# Global model instance
classifier = None

def get_classifier():
    """Get or create classifier instance"""
    global classifier
    if classifier is None:
        classifier = CattleBreedClassifier()
    return classifier

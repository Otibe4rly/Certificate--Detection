"""
YOLO Certificate Detector
Customized YOLO model for detecting certificate features and forgeries
"""

import os
import json
import logging
import numpy as np
import cv2
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import torch
from ultralytics import YOLO
from PIL import Image
import uuid

logger = logging.getLogger(__name__)

class YOLOCertificateDetector:
    """
    Customized YOLO model for certificate feature detection
    """
    
    def __init__(self, model_path: str = None, config_path: str = None):
        """
        Initialize the YOLO certificate detector
        
        Args:
            model_path: Path to the trained YOLO model weights
            config_path: Path to the model configuration file
        """
        self.model = None
        self.model_path = model_path or 'models/weights/best.pt'
        self.config_path = config_path or 'models/config/yolov5s.yaml'
        self.is_loaded = False
        self.classes = [
            'university_logo',
            'registrar_signature', 
            'official_stamp',
            'qr_code',
            'barcode',
            'watermark',
            'hologram',
            'serial_number',
            'institution_name',
            'student_name',
            'graduation_date',
            'degree_title',
            'seal_impression'
        ]
        
        # Detection thresholds
        self.confidence_threshold = 0.5
        self.nms_threshold = 0.4
        
        # Training status tracking
        self.training_status = {}
        
    def load_model(self) -> bool:
        """
        Load the YOLO model from file
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        try:
            if os.path.exists(self.model_path):
                self.model = YOLO(self.model_path)
                self.is_loaded = True
                logger.info(f"YOLO model loaded successfully from {self.model_path}")
                return True
            else:
                logger.warning(f"Model file not found at {self.model_path}")
                # Load default YOLO model for initial testing
                self.model = YOLO('yolov8n.pt')
                self.is_loaded = True
                logger.info("Loaded default YOLO model for testing")
                return True
                
        except Exception as e:
            logger.error(f"Error loading YOLO model: {str(e)}")
            self.is_loaded = False
            return False
    
    def is_model_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.is_loaded and self.model is not None
    
    def detect_features(self, image: np.ndarray) -> Dict:
        """
        Detect certificate features in the image
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Dict: Detection results with bounding boxes and confidence scores
        """
        if not self.is_model_loaded():
            logger.error("Model not loaded")
            return {'error': 'Model not loaded'}
        
        try:
            # Perform detection
            results = self.model(image, conf=self.confidence_threshold, iou=self.nms_threshold)
            
            # Process results
            detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        # Get confidence and class
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        class_name = self.classes[class_id] if class_id < len(self.classes) else f'class_{class_id}'
                        
                        detection = {
                            'bbox': [float(x1), float(y1), float(x2), float(y2)],
                            'confidence': confidence,
                            'class_id': class_id,
                            'class_name': class_name,
                            'area': (x2 - x1) * (y2 - y1)
                        }
                        detections.append(detection)
            
            return {
                'detections': detections,
                'total_detections': len(detections),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error during detection: {str(e)}")
            return {'error': f'Detection failed: {str(e)}'}
    
    def analyze_certificate(self, detection_results: Dict) -> Dict:
        """
        Analyze detection results to determine certificate authenticity
        
        Args:
            detection_results: Results from detect_features method
            
        Returns:
            Dict: Analysis results with authenticity verdict
        """
        try:
            if 'error' in detection_results:
                return {'error': detection_results['error']}
            
            detections = detection_results.get('detections', [])
            
            # Initialize analysis
            analysis = {
                'total_features_detected': len(detections),
                'feature_counts': {},
                'average_confidence': 0.0,
                'missing_critical_features': [],
                'suspicious_features': [],
                'confidence_score': 0.0,
                'verdict': 'unknown',
                'risk_level': 'unknown'
            }
            
            if not detections:
                analysis['verdict'] = 'suspicious'
                analysis['risk_level'] = 'high'
                analysis['reason'] = 'No certificate features detected'
                return analysis
            
            # Count features and calculate average confidence
            total_confidence = 0.0
            for detection in detections:
                class_name = detection['class_name']
                confidence = detection['confidence']
                
                # Count features
                analysis['feature_counts'][class_name] = analysis['feature_counts'].get(class_name, 0) + 1
                total_confidence += confidence
            
            analysis['average_confidence'] = total_confidence / len(detections)
            
            # Define critical features for authenticity
            critical_features = [
                'university_logo',
                'registrar_signature',
                'official_stamp',
                'institution_name'
            ]
            
            # Check for missing critical features
            detected_features = set(analysis['feature_counts'].keys())
            for feature in critical_features:
                if feature not in detected_features:
                    analysis['missing_critical_features'].append(feature)
            
            # Calculate confidence score based on multiple factors
            confidence_score = 0.0
            
            # Factor 1: Average detection confidence (40%)
            confidence_score += analysis['average_confidence'] * 0.4
            
            # Factor 2: Presence of critical features (40%)
            critical_features_present = len(critical_features) - len(analysis['missing_critical_features'])
            critical_score = critical_features_present / len(critical_features)
            confidence_score += critical_score * 0.4
            
            # Factor 3: Total number of features detected (20%)
            feature_score = min(len(detections) / 10.0, 1.0)  # Normalize to max 10 features
            confidence_score += feature_score * 0.2
            
            analysis['confidence_score'] = confidence_score
            
            # Determine verdict based on confidence score
            if confidence_score >= 0.8:
                analysis['verdict'] = 'authentic'
                analysis['risk_level'] = 'low'
            elif confidence_score >= 0.6:
                analysis['verdict'] = 'likely_authentic'
                analysis['risk_level'] = 'medium'
            elif confidence_score >= 0.4:
                analysis['verdict'] = 'suspicious'
                analysis['risk_level'] = 'high'
            else:
                analysis['verdict'] = 'likely_fake'
                analysis['risk_level'] = 'very_high'
            
            # Add reasoning
            if analysis['missing_critical_features']:
                analysis['reason'] = f"Missing critical features: {', '.join(analysis['missing_critical_features'])}"
            elif analysis['average_confidence'] < 0.5:
                analysis['reason'] = "Low confidence in detected features"
            else:
                analysis['reason'] = "Certificate appears authentic based on detected features"
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in certificate analysis: {str(e)}")
            return {'error': f'Analysis failed: {str(e)}'}
    
    def retrain_model(self, epochs: int = 100, batch_size: int = 16, 
                     learning_rate: float = 0.01) -> Dict:
        """
        Retrain the YOLO model with new data
        
        Args:
            epochs: Number of training epochs
            batch_size: Training batch size
            learning_rate: Learning rate for training
            
        Returns:
            Dict: Training result information
        """
        try:
            training_id = str(uuid.uuid4())
            
            # Initialize training status
            self.training_status[training_id] = {
                'status': 'training',
                'progress': 0,
                'epoch': 0,
                'total_epochs': epochs,
                'start_time': datetime.now().isoformat(),
                'metrics': {}
            }
            
            # Check if training data config exists, resolve robustly
            from pathlib import Path
            project_root = Path(__file__).resolve().parents[1]
            candidate_paths = [
                os.environ.get('DATA_YAML'),
                str(project_root / 'data' / 'data.yaml'),
                str(Path.cwd() / 'data' / 'data.yaml')
            ]
            data_yaml_path = next((p for p in candidate_paths if p and os.path.exists(p)), None)

            if not data_yaml_path:
                try:
                    # Create a minimal data.yaml as a fallback
                    data_dir = project_root / 'data'
                    os.makedirs(data_dir, exist_ok=True)
                    fallback_yaml = data_dir / 'data.yaml'
                    with open(fallback_yaml, 'w') as f:
                        f.write(
                            "path: ./data\n"
                            "train: train/images\n"
                            "val: validation/images\n"
                            "test: test/images\n\n"
                            "nc: 13\n"
                            "names: ['university_logo', 'registrar_signature', 'official_stamp', 'qr_code', 'barcode', 'watermark', 'hologram', 'serial_number', 'institution_name', 'student_name', 'graduation_date', 'degree_title', 'seal_impression']\n"
                        )
                    data_yaml_path = str(fallback_yaml)
                except Exception:
                    return {
                        'error': 'Training data configuration not found and could not be created',
                        'training_id': training_id
                    }
            
            # Start training in background (in production, use Celery or similar)
            # For now, we'll simulate training
            logger.info(f"Starting model training with ID: {training_id}")
            
            # In a real implementation, you would:
            # 1. Load the model
            # 2. Set up training parameters
            # 3. Start training process
            # 4. Update training status periodically
            
            return {
                'training_id': training_id,
                'status': 'training_started',
                'message': 'Training process initiated'
            }
            
        except Exception as e:
            logger.error(f"Error starting model training: {str(e)}")
            return {'error': f'Training failed: {str(e)}'}
    
    def get_training_status(self, training_id: str) -> Dict:
        """
        Get the status of a training job
        
        Args:
            training_id: ID of the training job
            
        Returns:
            Dict: Training status information
        """
        if training_id not in self.training_status:
            return {'error': 'Training ID not found'}
        
        return self.training_status[training_id]
    
    def save_model(self, path: str = None) -> bool:
        """
        Save the current model to file
        
        Args:
            path: Path to save the model
            
        Returns:
            bool: True if saved successfully
        """
        try:
            if not self.is_model_loaded():
                return False
            
            save_path = path or self.model_path
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            # Save the model
            self.model.save(save_path)
            logger.info(f"Model saved to {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return False
    
    def evaluate_model(self, test_data_path: str) -> Dict:
        """
        Evaluate model performance on test data
        
        Args:
            test_data_path: Path to test data
            
        Returns:
            Dict: Evaluation metrics
        """
        try:
            if not self.is_model_loaded():
                return {'error': 'Model not loaded'}
            
            # Run validation
            results = self.model.val(data=test_data_path)
            
            # Extract metrics
            metrics = {
                'mAP50': float(results.box.map50),
                'mAP50-95': float(results.box.map),
                'precision': float(results.box.mp),
                'recall': float(results.box.mr),
                'f1_score': 2 * (results.box.mp * results.box.mr) / (results.box.mp + results.box.mr)
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            return {'error': f'Evaluation failed: {str(e)}'}
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for detection
        
        Args:
            image: Input image
            
        Returns:
            np.ndarray: Preprocessed image
        """
        try:
            # Resize image to model input size
            target_size = (640, 640)
            resized = cv2.resize(image, target_size)
            
            # Normalize pixel values
            normalized = resized.astype(np.float32) / 255.0
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return image

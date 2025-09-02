import os
import yaml
import logging
import argparse
from pathlib import Path
from ultralytics import YOLO
import shutil
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_data_yaml(data_path: str, output_path: str = 'data/data.yaml'):
    """
    Create YAML configuration file for YOLO training
    
    Args:
        data_path: Path to the dataset
        output_path: Path to save the YAML file
    """
    try:
        # Define paths
        train_path = os.path.join(data_path, 'train', 'images')
        val_path = os.path.join(data_path, 'val', 'images')
        test_path = os.path.join(data_path, 'test', 'images')
        
        # Define classes
        classes = [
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
        
        # Create YAML content
        data_config = {
            'path': data_path,
            'train': train_path,
            'val': val_path,
            'test': test_path,
            'nc': len(classes),
            'names': classes
        }
        
        # Save YAML file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            yaml.dump(data_config, f, default_flow_style=False)
        
        logger.info(f"Data configuration saved to {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Error creating data YAML: {str(e)}")
        return None

def prepare_dataset(data_path: str, output_path: str = 'data'):
    """
    Prepare dataset for YOLO training
    
    Args:
        data_path: Path to raw dataset
        output_path: Path to save prepared dataset
    """
    try:
        # Create directory structure
        for split in ['train', 'val', 'test']:
            for subdir in ['images', 'labels']:
                os.makedirs(os.path.join(output_path, split, subdir), exist_ok=True)
        
        # Copy and organize files
        # This is a simplified version - you would need to implement
        # the actual file copying logic based on your dataset structure
        
        logger.info("Dataset preparation completed")
        return True
        
    except Exception as e:
        logger.error(f"Error preparing dataset: {str(e)}")
        return False

def train_yolo_model(data_yaml_path: str, epochs: int = 100, batch_size: int = 16,
                    img_size: int = 640, model_size: str = 's'):
    """
    Train YOLO model
    
    Args:
        data_yaml_path: Path to data configuration YAML
        epochs: Number of training epochs
        batch_size: Training batch size
        img_size: Input image size
        model_size: YOLO model size (n, s, m, l, x)
    """
    try:
        # Load base model
        model = YOLO(f'yolov8{model_size}.pt')
        
        # Start training
        logger.info("Starting YOLO training...")
        
        results = model.train(
            data=data_yaml_path,
            epochs=epochs,
            batch=batch_size,
            imgsz=img_size,
            patience=20,
            save=True,
            save_period=10,
            device='auto',
            workers=8,
            project='runs/train',
            name=f'certificate_detection_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
        )
        
        logger.info("Training completed successfully!")
        
        # Save the best model
        best_model_path = results.save_dir / 'weights' / 'best.pt'
        final_model_path = 'models/weights/best.pt'
        
        os.makedirs(os.path.dirname(final_model_path), exist_ok=True)
        shutil.copy2(best_model_path, final_model_path)
        
        logger.info(f"Best model saved to {final_model_path}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        return None

def validate_model(model_path: str, data_yaml_path: str):
    """
    Validate trained model
    
    Args:
        model_path: Path to trained model
        data_yaml_path: Path to data configuration YAML
    """
    try:
        # Load trained model
        model = YOLO(model_path)
        
        # Run validation
        logger.info("Running model validation...")
        
        results = model.val(data=data_yaml_path)
        
        # Print metrics
        logger.info("Validation Results:")
        logger.info(f"mAP50: {results.box.map50:.4f}")
        logger.info(f"mAP50-95: {results.box.map:.4f}")
        logger.info(f"Precision: {results.box.mp:.4f}")
        logger.info(f"Recall: {results.box.mr:.4f}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error during validation: {str(e)}")
        return None

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train YOLO model for certificate detection')
    parser.add_argument('--data', type=str, required=True, help='Path to dataset')
    parser.add_argument('--epochs', type=int, default=100, help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=16, help='Training batch size')
    parser.add_argument('--img-size', type=int, default=640, help='Input image size')
    parser.add_argument('--model-size', type=str, default='s', choices=['n', 's', 'm', 'l', 'x'], 
                       help='YOLO model size')
    parser.add_argument('--validate-only', action='store_true', help='Only validate existing model')
    
    args = parser.parse_args()
    
    # Check if dataset exists
    if not os.path.exists(args.data):
        logger.error(f"Dataset path does not exist: {args.data}")
        return
    
    # Create data configuration
    data_yaml_path = create_data_yaml(args.data)
    if not data_yaml_path:
        logger.error("Failed to create data configuration")
        return
    
    if args.validate_only:
        # Only validate existing model
        model_path = 'models/weights/best.pt'
        if not os.path.exists(model_path):
            logger.error(f"Model not found: {model_path}")
            return
        
        validate_model(model_path, data_yaml_path)
    else:
        # Prepare dataset
        if not prepare_dataset(args.data):
            logger.error("Failed to prepare dataset")
            return
        
        # Train model
        results = train_yolo_model(
            data_yaml_path=data_yaml_path,
            epochs=args.epochs,
            batch_size=args.batch_size,
            img_size=args.img_size,
            model_size=args.model_size
        )
        
        if results:
            # Validate model
            model_path = 'models/weights/best.pt'
            validate_model(model_path, data_yaml_path)

if __name__ == '__main__':
    main()

"""
Quick Start Script for Certificate Detection System
Helps users get started quickly with the system
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        return False
    logger.info(f"Python version: {sys.version}")
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        'models/weights',
        'data/training/images',
        'data/training/labels',
        'data/validation/images',
        'data/validation/labels',
        'data/test/images',
        'data/test/labels',
        'uploads',
        'results',
        'logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def install_dependencies():
    """Install required dependencies"""
    try:
        logger.info("Installing dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False

def download_sample_model():
    """Download a sample YOLO model for testing"""
    try:
        logger.info("Downloading sample YOLO model...")
        from ultralytics import YOLO
        
        # Download a small YOLO model for testing
        model = YOLO('yolov8n.pt')
        
        # Save it as our initial model
        os.makedirs('models/weights', exist_ok=True)
        model.save('models/weights/best.pt')
        
        logger.info("Sample model downloaded successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to download sample model: {e}")
        return False

def create_sample_data():
    """Create sample data structure"""
    try:
        # Create sample data.yaml
        data_yaml_content = """path: ./data
train: train/images
val: validation/images
test: test/images

nc: 13
names: ['university_logo', 'registrar_signature', 'official_stamp', 'qr_code', 
        'barcode', 'watermark', 'hologram', 'serial_number', 'institution_name',
        'student_name', 'graduation_date', 'degree_title', 'seal_impression']
"""
        
        with open('data/data.yaml', 'w') as f:
            f.write(data_yaml_content)
        
        logger.info("Sample data configuration created")
        return True
    except Exception as e:
        logger.error(f"Failed to create sample data: {e}")
        return False

def run_tests():
    """Run system tests"""
    try:
        logger.info("Running system tests...")
        result = subprocess.run([sys.executable, "test_system.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("System tests passed!")
            return True
        else:
            logger.warning("Some tests failed, but system may still work")
            logger.info(result.stdout)
            return False
    except Exception as e:
        logger.error(f"Failed to run tests: {e}")
        return False

def start_server():
    """Start the API server"""
    try:
        logger.info("Starting API server...")
        logger.info("Server will be available at: http://localhost:5000")
        logger.info("Press Ctrl+C to stop the server")
        
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")

def main():
    """Main quick start function"""
    logger.info("Certificate Detection System - Quick Start")
    logger.info("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    logger.info("\nCreating directories...")
    create_directories()
    
    # Install dependencies
    logger.info("\nInstalling dependencies...")
    if not install_dependencies():
        logger.error("Failed to install dependencies")
        return False
    
    # Download sample model
    logger.info("\nSetting up sample model...")
    if not download_sample_model():
        logger.warning("Failed to download sample model, but system may still work")
    
    # Create sample data
    logger.info("\nCreating sample data...")
    if not create_sample_data():
        logger.warning("Failed to create sample data")
    
    # Run tests
    logger.info("\nRunning system tests...")
    run_tests()
    
    # Ask user what to do next
    logger.info("\n" + "=" * 50)
    logger.info("Quick start completed!")
    logger.info("\nWhat would you like to do next?")
    logger.info("1. Start the API server")
    logger.info("2. Train the model with your data")
    logger.info("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            start_server()
            break
        elif choice == "2":
            logger.info("\nTo train the model with your data:")
            logger.info("1. Place your certificate images in the data/training/images/ directory")
            logger.info("2. Annotate them using LabelImg or similar tool")
            logger.info("3. Run: python train_model.py --data ./data --epochs 100")
            break
        elif choice == "3":
            logger.info("Goodbye!")
            break
        else:
            logger.info("Invalid choice. Please enter 1, 2, or 3.")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

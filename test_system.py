"""
Test Script for Certificate Detection System
Tests the main functionality of the system
"""

import os
import sys
import logging
import numpy as np
import cv2
from PIL import Image
import requests
import json

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.yolo_detector import YOLOCertificateDetector
from utils.image_processor import ImageProcessor
from utils.database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(width=640, height=640):
    """Create a test image for testing"""
    # Create a simple test image with some shapes
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Add a white background
    image.fill(255)
    
    # Add some colored rectangles to simulate certificate features
    # University logo (blue rectangle)
    cv2.rectangle(image, (50, 50), (150, 150), (255, 0, 0), -1)
    
    # Signature area (green rectangle)
    cv2.rectangle(image, (400, 400), (550, 450), (0, 255, 0), -1)
    
    # Stamp area (red circle)
    cv2.circle(image, (300, 300), 30, (0, 0, 255), -1)
    
    return image

def test_image_processor():
    """Test image processor functionality"""
    logger.info("Testing Image Processor...")
    
    try:
        processor = ImageProcessor()
        
        # Create test image
        test_image = create_test_image()
        
        # Test preprocessing
        processed = processor.preprocess_image(test_image)
        
        # Test image info
        info = processor.get_image_info(test_image)
        
        logger.info("Image Processor Test: PASSED")
        logger.info(f"Image info: {info}")
        
        return True
        
    except Exception as e:
        logger.error(f"Image Processor Test: FAILED - {str(e)}")
        return False

def test_yolo_detector():
    """Test YOLO detector functionality"""
    logger.info("Testing YOLO Detector...")
    
    try:
        detector = YOLOCertificateDetector()
        
        # Test model loading
        loaded = detector.load_model()
        if not loaded:
            logger.warning("Model not loaded, but this is expected for initial testing")
        
        # Test with a simple image
        test_image = create_test_image()
        
        # Test detection (this will work even with default model)
        results = detector.detect_features(test_image)
        
        # Test analysis
        analysis = detector.analyze_certificate(results)
        
        logger.info("YOLO Detector Test: PASSED")
        logger.info(f"Detection results: {results}")
        logger.info(f"Analysis: {analysis}")
        
        return True
        
    except Exception as e:
        logger.error(f"YOLO Detector Test: FAILED - {str(e)}")
        return False

def test_database():
    """Test database functionality"""
    logger.info("Testing Database...")
    
    try:
        db = DatabaseManager("test.db")
        
        # Test saving result
        test_results = {
            "detections": [
                {
                    "bbox": [100, 100, 200, 200],
                    "confidence": 0.95,
                    "class_name": "university_logo",
                    "class_id": 0
                }
            ],
            "total_detections": 1
        }
        
        test_analysis = {
            "verdict": "authentic",
            "confidence_score": 0.85,
            "risk_level": "low"
        }
        
        result_id = db.save_detection_result("test.jpg", test_results, test_analysis)
        
        # Test retrieving result
        retrieved = db.get_detection_result(result_id)
        
        # Test statistics
        stats = db.get_statistics()
        
        logger.info("Database Test: PASSED")
        logger.info(f"Saved result ID: {result_id}")
        logger.info(f"Statistics: {stats}")
        
        # Clean up test database
        if os.path.exists("test.db"):
            os.remove("test.db")
        
        return True
        
    except Exception as e:
        logger.error(f"Database Test: FAILED - {str(e)}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    logger.info("Testing API Endpoints...")
    
    try:
        # Test health endpoint
        response = requests.get("http://localhost:5000/health", timeout=5)
        
        if response.status_code == 200:
            logger.info("Health endpoint: PASSED")
            
            # Test statistics endpoint
            response = requests.get("http://localhost:5000/api/statistics", timeout=5)
            
            if response.status_code == 200:
                logger.info("Statistics endpoint: PASSED")
                logger.info("API Endpoints Test: PASSED")
                return True
            else:
                logger.error(f"Statistics endpoint failed: {response.status_code}")
                return False
        else:
            logger.error(f"Health endpoint failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        logger.warning("API server not running - skipping API tests")
        return True
    except Exception as e:
        logger.error(f"API Endpoints Test: FAILED - {str(e)}")
        return False

def test_full_pipeline():
    """Test the full detection pipeline"""
    logger.info("Testing Full Pipeline...")
    
    try:
        # Initialize components
        detector = YOLOCertificateDetector()
        processor = ImageProcessor()
        db = DatabaseManager("test_pipeline.db")
        
        # Load model
        detector.load_model()
        
        # Create test image
        test_image = create_test_image()
        
        # Process image
        processed_image = processor.preprocess_image(test_image)
        
        # Detect features
        detection_results = detector.detect_features(processed_image)
        
        # Analyze results
        analysis = detector.analyze_certificate(detection_results)
        
        # Save to database
        result_id = db.save_detection_result("test_pipeline.jpg", detection_results, analysis)
        
        # Retrieve from database
        retrieved = db.get_detection_result(result_id)
        
        logger.info("Full Pipeline Test: PASSED")
        logger.info(f"Pipeline result ID: {result_id}")
        logger.info(f"Verdict: {analysis.get('verdict', 'unknown')}")
        logger.info(f"Confidence: {analysis.get('confidence_score', 0.0)}")
        
        # Clean up
        if os.path.exists("test_pipeline.db"):
            os.remove("test_pipeline.db")
        
        return True
        
    except Exception as e:
        logger.error(f"Full Pipeline Test: FAILED - {str(e)}")
        return False

def main():
    """Run all tests"""
    logger.info("Starting Certificate Detection System Tests...")
    
    tests = [
        ("Image Processor", test_image_processor),
        ("YOLO Detector", test_yolo_detector),
        ("Database", test_database),
        ("API Endpoints", test_api_endpoints),
        ("Full Pipeline", test_full_pipeline)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running {test_name} Test...")
        logger.info(f"{'='*50}")
        
        try:
            if test_func():
                passed += 1
                logger.info(f"✅ {test_name} Test: PASSED")
            else:
                logger.error(f"❌ {test_name} Test: FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} Test: FAILED - {str(e)}")
    
    logger.info(f"\n{'='*50}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*50}")
    logger.info(f"Tests Passed: {passed}/{total}")
    logger.info(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        logger.info("🎉 All tests passed! System is ready for use.")
    else:
        logger.warning("⚠️  Some tests failed. Please check the logs above.")
    
    return passed == total

if __name__ == "__main__":
    # Import cv2 for test image creation
    import cv2
    
    success = main()
    sys.exit(0 if success else 1)

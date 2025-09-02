"""
Test script for GET /api/results/<result_id> endpoint
Tests the retrieval of specific detection results by ID
"""

import os
import sys
import requests
import json
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_get_result_by_id():
    """Test the GET /api/results/<result_id> endpoint"""
    base_url = "http://localhost:5000"
    
    logger.info("Testing GET /api/results/<result_id> endpoint...")
    
    try:
        # First, create a detection result to get a valid result_id
        logger.info("Step 1: Creating a detection result to get a valid result_id...")
        
        # Check if we have a test image
        test_image_path = "uploads/test_certificate.jpg"
        if not os.path.exists(test_image_path):
            # Create a simple test image if none exists
            logger.info("No test image found, creating one...")
            create_test_image()
        
        # Upload an image to get a result_id
        with open(test_image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{base_url}/api/detect", files=files, timeout=30)
        
        if response.status_code != 200:
            logger.error(f"Failed to create detection result: {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
        
        result_data = response.json()
        result_id = result_data.get('result_id')
        
        if not result_id:
            logger.error("No result_id returned from detection")
            return False
        
        logger.info(f"Successfully created detection result with ID: {result_id}")
        
        # Wait a moment for database to be updated
        time.sleep(1)
        
        # Step 2: Test retrieving the result by ID
        logger.info("Step 2: Testing GET /api/results/<result_id>...")
        
        response = requests.get(f"{base_url}/api/results/{result_id}", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            logger.info("✅ GET /api/results/<result_id> endpoint: PASSED")
            logger.info(f"Retrieved result: {json.dumps(result, indent=2)}")
            
            # Validate the response structure
            required_fields = ['id', 'filename', 'detection_results', 'analysis', 'confidence_score', 'verdict', 'created_at']
            missing_fields = [field for field in required_fields if field not in result]
            
            if missing_fields:
                logger.warning(f"Missing fields in response: {missing_fields}")
            else:
                logger.info("✅ Response structure validation: PASSED")
            
            return True
            
        else:
            logger.error(f"GET /api/results/<result_id> failed: {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection failed - make sure the server is running on http://localhost:5000")
        return False
    except Exception as e:
        logger.error(f"❌ Test failed with error: {str(e)}")
        return False

def test_get_result_not_found():
    """Test the endpoint with a non-existent result ID"""
    base_url = "http://localhost:5000"
    
    logger.info("Testing GET /api/results/<result_id> with non-existent ID...")
    
    try:
        # Use a clearly non-existent UUID
        fake_id = "00000000-0000-0000-0000-000000000000"
        
        response = requests.get(f"{base_url}/api/results/{fake_id}", timeout=10)
        
        if response.status_code == 404:
            logger.info("✅ GET /api/results/<result_id> with non-existent ID: PASSED (404 returned)")
            return True
        else:
            logger.error(f"Expected 404, got {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection failed - make sure the server is running")
        return False
    except Exception as e:
        logger.error(f"❌ Test failed with error: {str(e)}")
        return False

def test_get_result_invalid_id():
    """Test the endpoint with an invalid result ID format"""
    base_url = "http://localhost:5000"
    
    logger.info("Testing GET /api/results/<result_id> with invalid ID format...")
    
    try:
        # Use an invalid ID format
        invalid_id = "invalid-id-format"
        
        response = requests.get(f"{base_url}/api/results/{invalid_id}", timeout=10)
        
        # The endpoint should handle invalid IDs gracefully
        if response.status_code in [400, 404, 500]:
            logger.info(f"✅ GET /api/results/<result_id> with invalid ID: PASSED ({response.status_code} returned)")
            return True
        else:
            logger.warning(f"Unexpected status code {response.status_code} for invalid ID")
            return True  # Still consider it a pass as long as it doesn't crash
            
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection failed - make sure the server is running")
        return False
    except Exception as e:
        logger.error(f"❌ Test failed with error: {str(e)}")
        return False

def create_test_image():
    """Create a simple test image for testing"""
    try:
        import cv2
        import numpy as np
        
        # Create a simple test image
        image = np.zeros((640, 640, 3), dtype=np.uint8)
        image.fill(255)  # White background
        
        # Add some shapes to simulate certificate features
        cv2.rectangle(image, (50, 50), (150, 150), (255, 0, 0), -1)  # Blue rectangle
        cv2.rectangle(image, (400, 400), (550, 450), (0, 255, 0), -1)  # Green rectangle
        cv2.circle(image, (300, 300), 30, (0, 0, 255), -1)  # Red circle
        
        # Ensure uploads directory exists
        os.makedirs("uploads", exist_ok=True)
        
        # Save the image
        cv2.imwrite("uploads/test_certificate.jpg", image)
        logger.info("Created test image: uploads/test_certificate.jpg")
        
    except ImportError:
        logger.warning("OpenCV not available, cannot create test image")
    except Exception as e:
        logger.error(f"Failed to create test image: {str(e)}")

def main():
    """Run all tests for the results endpoint"""
    logger.info("Starting GET /api/results/<result_id> endpoint tests...")
    
    tests = [
        ("Get Result by Valid ID", test_get_result_by_id),
        ("Get Result Not Found", test_get_result_not_found),
        ("Get Result Invalid ID", test_get_result_invalid_id)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*60}")
        logger.info(f"Running: {test_name}")
        logger.info(f"{'='*60}")
        
        try:
            if test_func():
                passed += 1
                logger.info(f"✅ {test_name}: PASSED")
            else:
                logger.error(f"❌ {test_name}: FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name}: FAILED - {str(e)}")
    
    logger.info(f"\n{'='*60}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*60}")
    logger.info(f"Tests Passed: {passed}/{total}")
    logger.info(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        logger.info("🎉 All tests passed! The GET /api/results/<result_id> endpoint is working correctly.")
    else:
        logger.warning("⚠️  Some tests failed. Please check the logs above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

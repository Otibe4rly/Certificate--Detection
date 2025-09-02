"""
Client Example for Certificate Detection System
Demonstrates how to use the API endpoints
"""

import requests
import json
import os
from pathlib import Path

class CertificateDetectionClient:
    """Client for interacting with the Certificate Detection API"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
    
    def health_check(self):
        """Check if the server is healthy"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Health check failed: {e}")
            return None
    
    def detect_certificate(self, image_path):
        """
        Detect features in a single certificate image
        
        Args:
            image_path: Path to the certificate image
            
        Returns:
            dict: Detection results
        """
        try:
            if not os.path.exists(image_path):
                print(f"Image file not found: {image_path}")
                return None
            
            with open(image_path, 'rb') as f:
                files = {'image': f}
                response = requests.post(f"{self.base_url}/api/detect", files=files, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Detection failed: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def batch_detect(self, image_paths):
        """
        Detect features in multiple certificate images
        
        Args:
            image_paths: List of paths to certificate images
            
        Returns:
            dict: Batch detection results
        """
        try:
            files = []
            for path in image_paths:
                if os.path.exists(path):
                    files.append(('images', open(path, 'rb')))
                else:
                    print(f"Image file not found: {path}")
            
            if not files:
                print("No valid image files found")
                return None
            
            response = requests.post(f"{self.base_url}/api/batch-detect", files=files, timeout=60)
            
            # Close files
            for _, f in files:
                f.close()
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Batch detection failed: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def get_result(self, result_id):
        """
        Get a specific detection result
        
        Args:
            result_id: ID of the detection result
            
        Returns:
            dict: Detection result
        """
        try:
            response = requests.get(f"{self.base_url}/api/results/{result_id}", timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to get result: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def get_all_results(self, page=1, per_page=10):
        """
        Get all detection results with pagination
        
        Args:
            page: Page number
            per_page: Results per page
            
        Returns:
            dict: Paginated results
        """
        try:
            params = {'page': page, 'per_page': per_page}
            response = requests.get(f"{self.base_url}/api/results", params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to get results: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def get_statistics(self):
        """
        Get detection statistics
        
        Returns:
            dict: Statistics data
        """
        try:
            response = requests.get(f"{self.base_url}/api/statistics", timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to get statistics: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def retrain_model(self, epochs=100, batch_size=16, learning_rate=0.01):
        """
        Retrain the model
        
        Args:
            epochs: Number of training epochs
            batch_size: Training batch size
            learning_rate: Learning rate
            
        Returns:
            dict: Training result
        """
        try:
            data = {
                'epochs': epochs,
                'batch_size': batch_size,
                'learning_rate': learning_rate
            }
            
            response = requests.post(
                f"{self.base_url}/api/retrain",
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Retraining failed: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def get_training_status(self, training_id):
        """
        Get training status
        
        Args:
            training_id: ID of the training session
            
        Returns:
            dict: Training status
        """
        try:
            response = requests.get(f"{self.base_url}/api/training-status/{training_id}", timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to get training status: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None

def print_detection_result(result):
    """Pretty print detection result"""
    if not result:
        print("No result to display")
        return
    
    print("\n" + "="*60)
    print("CERTIFICATE DETECTION RESULT")
    print("="*60)
    
    print(f"Result ID: {result.get('result_id', 'N/A')}")
    print(f"Filename: {result.get('filename', 'N/A')}")
    print(f"Timestamp: {result.get('timestamp', 'N/A')}")
    
    # Analysis
    analysis = result.get('analysis', {})
    print(f"\nANALYSIS:")
    print(f"  Verdict: {analysis.get('verdict', 'N/A')}")
    print(f"  Confidence Score: {analysis.get('confidence_score', 0.0):.3f}")
    print(f"  Risk Level: {analysis.get('risk_level', 'N/A')}")
    print(f"  Reason: {analysis.get('reason', 'N/A')}")
    
    # Detections
    detections = result.get('detection_results', {}).get('detections', [])
    print(f"\nDETECTED FEATURES ({len(detections)}):")
    for i, detection in enumerate(detections, 1):
        print(f"  {i}. {detection.get('class_name', 'Unknown')}")
        print(f"     Confidence: {detection.get('confidence', 0.0):.3f}")
        print(f"     Bounding Box: {detection.get('bbox', [])}")

def print_statistics(stats):
    """Pretty print statistics"""
    if not stats:
        print("No statistics to display")
        return
    
    print("\n" + "="*60)
    print("DETECTION STATISTICS")
    print("="*60)
    
    print(f"Total Detections: {stats.get('total_detections', 0)}")
    print(f"Authentic: {stats.get('authentic_count', 0)} ({stats.get('authentic_percentage', 0.0):.1f}%)")
    print(f"Likely Authentic: {stats.get('likely_authentic_count', 0)} ({stats.get('likely_authentic_percentage', 0.0):.1f}%)")
    print(f"Suspicious: {stats.get('suspicious_count', 0)} ({stats.get('suspicious_percentage', 0.0):.1f}%)")
    print(f"Fake: {stats.get('fake_count', 0)} ({stats.get('fake_percentage', 0.0):.1f}%)")
    print(f"Average Confidence: {stats.get('average_confidence', 0.0):.3f}")
    print(f"Last Updated: {stats.get('last_updated', 'N/A')}")

def main():
    """Main example function"""
    print("Certificate Detection System - Client Example")
    print("="*60)
    
    # Initialize client
    client = CertificateDetectionClient()
    
    # Check server health
    print("Checking server health...")
    health = client.health_check()
    if health:
        print(f"✅ Server is healthy: {health}")
    else:
        print("❌ Server is not responding")
        return
    
    # Get statistics
    print("\nGetting statistics...")
    stats = client.get_statistics()
    if stats:
        print_statistics(stats)
    
    # Example: Single detection (if you have a test image)
    test_image_path = "test_certificate.jpg"  # Replace with actual image path
    if os.path.exists(test_image_path):
        print(f"\nDetecting features in {test_image_path}...")
        result = client.detect_certificate(test_image_path)
        if result:
            print_detection_result(result)
        else:
            print("❌ Detection failed")
    else:
        print(f"\nTest image not found: {test_image_path}")
        print("To test detection, place a certificate image in the project directory")
        print("and update the test_image_path variable in this script.")
    
    # Example: Batch detection
    test_images = ["cert1.jpg", "cert2.jpg", "cert3.jpg"]  # Replace with actual image paths
    existing_images = [img for img in test_images if os.path.exists(img)]
    
    if existing_images:
        print(f"\nBatch detecting {len(existing_images)} images...")
        batch_result = client.batch_detect(existing_images)
        if batch_result:
            print(f"✅ Batch detection completed: {batch_result.get('total_processed', 0)} images processed")
        else:
            print("❌ Batch detection failed")
    
    # Example: Get recent results
    print("\nGetting recent results...")
    results = client.get_all_results(page=1, per_page=5)
    if results:
        print(f"✅ Found {results.get('total', 0)} total results")
        print(f"Showing page {results.get('page', 1)} of {results.get('pages', 1)}")
        
        for i, result in enumerate(results.get('results', []), 1):
            print(f"\nResult {i}:")
            print(f"  ID: {result.get('id', 'N/A')}")
            print(f"  Filename: {result.get('filename', 'N/A')}")
            print(f"  Verdict: {result.get('analysis', {}).get('verdict', 'N/A')}")
            print(f"  Confidence: {result.get('analysis', {}).get('confidence_score', 0.0):.3f}")
    else:
        print("❌ Failed to get results")
    
    print("\n" + "="*60)
    print("Client example completed!")
    print("="*60)

if __name__ == "__main__":
    main()

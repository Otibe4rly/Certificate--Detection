#!/usr/bin/env python3
"""
Test script for the /api/detect endpoint
Demonstrates how to send an image to the certificate detection API
"""

import requests
import json
import os
from pathlib import Path

def test_detect_endpoint():
    """Test the /api/detect endpoint"""
    
    # API endpoint URL
    url = "http://localhost:5000/api/detect"
    
    # Check if the server is running
    try:
        health_response = requests.get("http://localhost:5000/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Server is running and healthy")
            print(f"Health response: {health_response.json()}")
        else:
            print(f"❌ Server health check failed: {health_response.status_code}")
            return
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Make sure the Flask app is running with: python app.py")
        return
    
    # Look for test images in the uploads folder
    uploads_dir = Path("uploads")
    test_images = []
    
    if uploads_dir.exists():
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.pdf']:
            test_images.extend(uploads_dir.glob(ext))
    
    if not test_images:
        print("📁 No test images found in uploads folder")
        print("Please add some certificate images to the 'uploads' folder")
        print("Supported formats: JPG, PNG, PDF")
        return
    
    print(f"📸 Found {len(test_images)} test image(s)")
    
    # Test with the first available image
    test_image = test_images[0]
    print(f"🔍 Testing with: {test_image.name}")
    
    try:
        # Prepare the file for upload
        with open(test_image, 'rb') as f:
            files = {'image': (test_image.name, f, 'image/jpeg')}
            
            print(f"📤 Sending request to {url}...")
            response = requests.post(url, files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Detection successful!")
            print(f"📊 Result ID: {result.get('result_id')}")
            print(f"📁 Filename: {result.get('filename')}")
            print(f"🎯 Verdict: {result.get('verdict')}")
            print(f"📈 Confidence: {result.get('confidence_score', 0):.2f}")
            print(f"⏰ Timestamp: {result.get('timestamp')}")
            
            # Show detection results
            detection_results = result.get('detection_results', {})
            if detection_results:
                print("\n🔍 Detected Features:")
                for feature, details in detection_results.items():
                    if isinstance(details, dict) and 'confidence' in details:
                        print(f"  • {feature}: {details['confidence']:.2f}")
                    elif isinstance(details, (int, float)):
                        print(f"  • {feature}: {details}")
            
            # Show analysis
            analysis = result.get('analysis', {})
            if analysis:
                print("\n📋 Analysis:")
                for key, value in analysis.items():
                    if key != 'confidence_score' and key != 'verdict':
                        print(f"  • {key}: {value}")
                        
        else:
            print(f"❌ Detection failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_batch_detect():
    """Test the /api/batch-detect endpoint"""
    
    url = "http://localhost:5000/api/batch-detect"
    
    # Look for test images
    uploads_dir = Path("uploads")
    test_images = []
    
    if uploads_dir.exists():
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.pdf']:
            test_images.extend(uploads_dir.glob(ext))
    
    if len(test_images) < 2:
        print("📁 Need at least 2 images for batch detection test")
        return
    
    print(f"\n🔄 Testing batch detection with {len(test_images)} images...")
    
    try:
        files = []
        for img in test_images:
            files.append(('images', (img.name, open(img, 'rb'), 'image/jpeg')))
        
        response = requests.post(url, files=files, timeout=60)
        
        # Close files
        for _, (_, f, _) in files:
            f.close()
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Batch detection successful!")
            print(f"📊 Processed {len(result.get('results', []))} images")
            
            for i, img_result in enumerate(result.get('results', [])):
                print(f"  {i+1}. {img_result.get('filename')}: {img_result.get('verdict')}")
                
        else:
            print(f"❌ Batch detection failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Batch detection error: {e}")

if __name__ == "__main__":
    print("🚀 Certificate Detection System - API Test")
    print("=" * 50)
    
    # Test single detection
    test_detect_endpoint()
    
    # Test batch detection
    test_batch_detect()
    
    print("\n" + "=" * 50)
    print("✨ Test completed!")
    print("\nTo use the API manually:")
    print("1. Single detection: POST http://localhost:5000/api/detect")
    print("2. Batch detection: POST http://localhost:5000/api/batch-detect")
    print("3. Health check: GET http://localhost:5000/health")
    print("4. View results: GET http://localhost:5000/api/results")

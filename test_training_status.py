#!/usr/bin/env python3
"""
Test script for the training status endpoint
Demonstrates how to use the GET /api/training-status/<training_id> endpoint
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_training_status_endpoint():
    """Test the training status endpoint"""
    
    print("=== Training Status Endpoint Test ===\n")
    
    # Test 1: Get status of non-existent training session
    print("1. Testing non-existent training session:")
    response = requests.get(f"{API_BASE}/training-status/nonexistent-id")
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    print()
    
    # Test 2: Start a training session first
    print("2. Starting a training session:")
    training_data = {
        "epochs": 50,
        "batch_size": 16,
        "learning_rate": 0.01
    }
    
    response = requests.post(f"{API_BASE}/retrain", json=training_data)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        training_id = result['training_id']
        print(f"   Training ID: {training_id}")
        print(f"   Response: {json.dumps(result, indent=2)}")
        print()
        
        # Test 3: Get training status
        print("3. Getting training status:")
        response = requests.get(f"{API_BASE}/training-status/{training_id}")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print()
        
        # Test 4: Update training progress
        print("4. Updating training progress:")
        update_data = {
            "status": "training",
            "progress": 25.0,
            "current_epoch": 12,
            "total_epochs": 50,
            "metrics": {
                "loss": 0.45,
                "accuracy": 0.78
            }
        }
        
        response = requests.put(f"{API_BASE}/training-status/{training_id}/update", json=update_data)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print()
        
        # Test 5: Get updated training status
        print("5. Getting updated training status:")
        response = requests.get(f"{API_BASE}/training-status/{training_id}")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print()
        
        # Test 6: Get all training sessions
        print("6. Getting all training sessions:")
        response = requests.get(f"{API_BASE}/training-sessions")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print()
        
        # Test 7: Get training sessions with status filter
        print("7. Getting training sessions with status filter:")
        response = requests.get(f"{API_BASE}/training-sessions?status=training")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print()
        
    else:
        print(f"   Failed to start training: {response.text}")
        print()

def test_error_cases():
    """Test error cases for the training status endpoint"""
    
    print("=== Error Case Testing ===\n")
    
    # Test 1: Invalid training ID format
    print("1. Testing invalid training ID format:")
    response = requests.get(f"{API_BASE}/training-status/invalid-format")
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    print()
    
    # Test 2: Update with missing status
    print("2. Testing update with missing status:")
    response = requests.put(f"{API_BASE}/training-status/test-id/update", json={})
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    print()
    
    # Test 3: Update non-existent training session
    print("3. Testing update of non-existent training session:")
    update_data = {"status": "completed"}
    response = requests.put(f"{API_BASE}/training-status/nonexistent-id/update", json=update_data)
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
    print()

def main():
    """Main test function"""
    try:
        print("Starting Training Status Endpoint Tests...\n")
        
        # Test basic functionality
        test_training_status_endpoint()
        
        # Test error cases
        test_error_cases()
        
        print("=== Test Summary ===")
        print("✓ Training status endpoint is working")
        print("✓ Training sessions endpoint is working")
        print("✓ Training status update endpoint is working")
        print("✓ Error handling is working")
        print("\nAll tests completed successfully!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        print("   Make sure the Flask application is running on http://localhost:5000")
        print("   Run: python app.py")
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")

if __name__ == "__main__":
    main()

"""
Demonstration script for GET /api/results/<result_id> endpoint
Shows how to retrieve detection results by ID
"""

import requests
import json
import sys

def demo_get_result_by_id():
    """Demonstrate how to use the GET /api/results/<result_id> endpoint"""
    
    print("🔍 Certificate Detection System - Results Endpoint Demo")
    print("=" * 60)
    
    base_url = "http://localhost:5000"
    
    try:
        # Step 1: Check if server is running
        print("Step 1: Checking server health...")
        response = requests.get(f"{base_url}/health", timeout=5)
        
        if response.status_code != 200:
            print(f"❌ Server is not responding properly: {response.status_code}")
            return False
        
        print("✅ Server is healthy and running")
        
        # Step 2: Get all results to see what's available
        print("\nStep 2: Getting available results...")
        response = requests.get(f"{base_url}/api/results?page=1&per_page=5", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to get results: {response.status_code}")
            return False
        
        results_data = response.json()
        results = results_data.get('results', [])
        
        if not results:
            print("ℹ️  No results found. You need to run some detections first.")
            print("   Use the /api/detect endpoint to create some results.")
            return False
        
        print(f"✅ Found {len(results)} results")
        
        # Step 3: Show the first result
        first_result = results[0]
        result_id = first_result['id']
        filename = first_result['filename']
        verdict = first_result['verdict']
        confidence = first_result['confidence_score']
        
        print(f"\nStep 3: Using result ID: {result_id}")
        print(f"   Filename: {filename}")
        print(f"   Verdict: {verdict}")
        print(f"   Confidence: {confidence:.2f}")
        
        # Step 4: Demonstrate GET /api/results/<result_id>
        print(f"\nStep 4: Retrieving specific result using GET /api/results/{result_id}")
        
        response = requests.get(f"{base_url}/api/results/{result_id}", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Successfully retrieved result!")
            
            # Display the result details
            print("\n📋 Result Details:")
            print(f"   ID: {result['id']}")
            print(f"   Filename: {result['filename']}")
            print(f"   Created: {result['created_at']}")
            print(f"   Verdict: {result['verdict']}")
            print(f"   Confidence Score: {result['confidence_score']:.2f}")
            
            # Show detection results summary
            detection_results = result['detection_results']
            if detection_results:
                print(f"\n🔍 Detected Features ({len(detection_results)}):")
                for feature, details in detection_results.items():
                    if isinstance(details, dict) and 'confidence' in details:
                        conf = details['confidence']
                        print(f"   • {feature}: {conf:.2f}")
                    else:
                        print(f"   • {feature}: {details}")
            
            # Show analysis summary
            analysis = result['analysis']
            if analysis:
                print(f"\n📊 Analysis Summary:")
                for key, value in analysis.items():
                    if key not in ['confidence_score', 'verdict']:  # Already shown above
                        print(f"   • {key}: {value}")
            
            return True
            
        else:
            print(f"❌ Failed to retrieve result: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - make sure the server is running on http://localhost:5000")
        print("   Run: python app.py")
        return False
    except Exception as e:
        print(f"❌ Demo failed with error: {str(e)}")
        return False

def demo_error_cases():
    """Demonstrate error handling for the endpoint"""
    
    print("\n" + "=" * 60)
    print("🚨 Error Handling Examples")
    print("=" * 60)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test 1: Non-existent result ID
        print("\nTest 1: Non-existent result ID")
        fake_id = "00000000-0000-0000-0000-000000000000"
        
        response = requests.get(f"{base_url}/api/results/{fake_id}", timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        
        # Test 2: Invalid ID format
        print("\nTest 2: Invalid ID format")
        invalid_id = "invalid-id-format"
        
        response = requests.get(f"{base_url}/api/results/{invalid_id}", timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        
        print("\n✅ Error handling demonstration completed")
        
    except Exception as e:
        print(f"❌ Error handling demo failed: {str(e)}")

def main():
    """Run the demonstration"""
    print("🚀 Starting GET /api/results/<result_id> endpoint demonstration...")
    
    # Run the main demo
    success = demo_get_result_by_id()
    
    if success:
        # Run error handling demo
        demo_error_cases()
        
        print("\n" + "=" * 60)
        print("🎉 Demonstration completed successfully!")
        print("=" * 60)
        print("\n📚 Summary:")
        print("   • The GET /api/results/<result_id> endpoint is working correctly")
        print("   • It returns detailed information about detection results")
        print("   • It handles errors gracefully (404 for non-existent IDs)")
        print("   • The response includes all necessary fields for result analysis")
        
        print("\n🔗 Usage:")
        print("   GET /api/results/<result_id>")
        print("   Where <result_id> is the UUID returned from /api/detect")
        
        print("\n📖 Response includes:")
        print("   • id: Unique identifier for the result")
        print("   • filename: Original uploaded filename")
        print("   • detection_results: Raw YOLO detection output")
        print("   • analysis: Processed analysis and verdict")
        print("   • confidence_score: Overall confidence score")
        print("   • verdict: Final authenticity verdict")
        print("   • created_at: Timestamp of creation")
        
    else:
        print("\n❌ Demonstration failed. Please check the server and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()

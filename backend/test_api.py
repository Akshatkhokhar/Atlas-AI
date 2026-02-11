"""
Quick test script to verify the API is working
Run: python test_api.py
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_llm_health():
    """Test LLM health endpoint"""
    print("\n=== Testing LLM Health Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/health/llm")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_generate_response():
    """Test generate-response endpoint"""
    print("\n=== Testing Generate Response Endpoint ===")
    try:
        payload = {
            "current_message": "Hello, how are you?",
            "selected_memories": [],
            "conversation_history": []
        }
        
        print(f"Sending: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{BASE_URL}/generate-response",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_memory_active():
    """Test memory/active endpoint"""
    print("\n=== Testing Memory Active Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/memory/active")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Backend API Test Suite")
    print("=" * 60)
    
    results = {
        "Health Check": test_health(),
        "LLM Health Check": test_llm_health(),
        "Generate Response": test_generate_response(),
        "Memory Active": test_memory_active()
    }
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print("=" * 60)
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print("\n" + "=" * 60)
    all_passed = all(results.values())
    if all_passed:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed. Check the output above.")
    print("=" * 60)

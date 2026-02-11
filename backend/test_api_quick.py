"""
Quick API test to verify the system works
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_generate_response():
    """Test response generation"""
    print("Testing response generation...")
    
    payload = {
        "current_message": "Hi, I prefer calls after 11 AM",
        "selected_memories": [],
        "conversation_history": []
    }
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {data.get('response', 'No response')}")
    else:
        print(f"Error: {response.text}")
    print()

def test_memory_active():
    """Test active memories endpoint"""
    print("Testing active memories endpoint...")
    response = requests.get(f"{BASE_URL}/memory/active")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

if __name__ == "__main__":
    print("=" * 60)
    print("Quick API Test")
    print("=" * 60)
    print()
    
    try:
        test_health()
        test_generate_response()
        test_memory_active()
        
        print("=" * 60)
        print("All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to backend!")
        print("Make sure the backend is running:")
        print("  cd backend")
        print("  .\\run_full.bat")
    except Exception as e:
        print(f"ERROR: {str(e)}")

"""
Complete system diagnostic - tests everything
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_health():
    """Test health endpoint"""
    print_section("TEST 1: Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {response.json()}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to backend!")
        print("   Make sure backend is running:")
        print("   cd backend")
        print("   .\\run_full.bat")
        return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def test_llm_health():
    """Test LLM health endpoint"""
    print_section("TEST 2: LLM Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health/llm", timeout=10)
        if response.status_code == 200:
            print(f"✅ Status: {response.status_code}")
            print(f"✅ LLM is connected and working!")
            return True
        else:
            print(f"❌ Status: {response.status_code}")
            print(f"❌ Response: {response.json()}")
            return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def test_generate_response():
    """Test response generation with real API"""
    print_section("TEST 3: Generate Response (Real AI)")
    
    payload = {
        "current_message": "Hi, I prefer calls after 11 AM",
        "selected_memories": [],
        "conversation_history": []
    }
    
    try:
        print(f"📤 Sending request...")
        print(f"   Message: {payload['current_message']}")
        
        response = requests.post(
            f"{BASE_URL}/generate-response",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"\n📥 Response received:")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', 'No response')
            print(f"   ✅ AI Response: {response_text}")
            
            # Check if it's the error message
            if "I apologize, but I'm having trouble" in response_text:
                print(f"\n   ⚠️  WARNING: Got fallback error message!")
                print(f"   This means the LLM call failed.")
                return False
            else:
                print(f"\n   ✅ SUCCESS: Real AI response received!")
                return True
        else:
            print(f"   ❌ Error: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ ERROR: Request timed out (>30 seconds)")
        print(f"   This might be an API issue or slow connection")
        return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def test_memory_active():
    """Test active memories endpoint"""
    print_section("TEST 4: Active Memories")
    try:
        response = requests.get(f"{BASE_URL}/memory/active", timeout=5)
        print(f"✅ Status: {response.status_code}")
        data = response.json()
        print(f"✅ Memories: {len(data.get('memories', []))} found")
        return True
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def check_env_file():
    """Check .env configuration"""
    print_section("TEST 5: Configuration Check")
    try:
        with open('.env', 'r') as f:
            content = f.read()
            
        print("Checking .env file...")
        
        # Check API key
        if 'OPENAI_API_KEY=' in content:
            key_line = [line for line in content.split('\n') if 'OPENAI_API_KEY=' in line and not line.strip().startswith('#')][0]
            key = key_line.split('=')[1].strip()
            
            if key.startswith('sk-proj-'):
                print(f"✅ API Key: Found (starts with sk-proj-)")
                print(f"   Key length: {len(key)} characters")
            elif key.startswith('sk-'):
                print(f"✅ API Key: Found (starts with sk-)")
                print(f"   Key length: {len(key)} characters")
            else:
                print(f"❌ API Key: Invalid format (should start with sk-)")
                return False
        else:
            print(f"❌ API Key: Not found in .env")
            return False
        
        # Check model
        if 'OPENAI_MODEL=' in content:
            model_line = [line for line in content.split('\n') if 'OPENAI_MODEL=' in line and not line.strip().startswith('#')][0]
            model = model_line.split('=')[1].strip()
            print(f"✅ Model: {model}")
            
            if model not in ['gpt-4o-mini', 'gpt-4o', 'gpt-4', 'gpt-3.5-turbo']:
                print(f"   ⚠️  WARNING: Unusual model name")
        else:
            print(f"❌ Model: Not found in .env")
            return False
        
        return True
        
    except FileNotFoundError:
        print(f"❌ ERROR: .env file not found!")
        return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def main():
    print("\n" + "=" * 60)
    print("  COMPLETE SYSTEM DIAGNOSTIC")
    print("=" * 60)
    print("\nThis will test your entire system setup.\n")
    
    results = {
        "health": False,
        "llm_health": False,
        "generate_response": False,
        "memory_active": False,
        "config": False
    }
    
    # Test configuration first
    results["config"] = check_env_file()
    
    # Test backend connectivity
    results["health"] = test_health()
    
    if not results["health"]:
        print("\n" + "=" * 60)
        print("  DIAGNOSTIC FAILED")
        print("=" * 60)
        print("\n❌ Backend is not running or not accessible.")
        print("\nStart the backend first:")
        print("  cd backend")
        print("  .\\run_full.bat")
        sys.exit(1)
    
    # Test LLM connectivity
    results["llm_health"] = test_llm_health()
    
    # Test response generation
    results["generate_response"] = test_generate_response()
    
    # Test memory endpoint
    results["memory_active"] = test_memory_active()
    
    # Summary
    print("\n" + "=" * 60)
    print("  DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    all_passed = all(results.values())
    
    for test, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test.replace('_', ' ').title()}")
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("  ✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\n🎉 Your system is working correctly!")
        print("\nNext steps:")
        print("1. Start frontend: cd frontend && npm run dev")
        print("2. Open: http://localhost:5173")
        print("3. Start chatting!")
    else:
        print("  ❌ SOME TESTS FAILED")
        print("=" * 60)
        print("\n🔧 Issues found:")
        
        if not results["config"]:
            print("\n❌ Configuration Issue:")
            print("   Check your .env file has:")
            print("   - Valid OPENAI_API_KEY (starts with sk-)")
            print("   - OPENAI_MODEL=gpt-4o-mini")
        
        if not results["llm_health"]:
            print("\n❌ LLM Connection Issue:")
            print("   Your API key might be invalid or expired")
            print("   Get a new key from: https://platform.openai.com/account/api-keys")
        
        if not results["generate_response"]:
            print("\n❌ Response Generation Issue:")
            print("   The LLM call is failing")
            print("   Check backend logs for detailed error messages")
        
        print("\n📝 Check backend terminal for detailed error logs")
    
    print("\n")

if __name__ == "__main__":
    main()

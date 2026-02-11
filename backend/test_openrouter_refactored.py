"""
Test OpenRouter API with refactored client
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.clients.llm_client import LLMClient, LLMAPIError

api_key = os.getenv("OPENROUTER_API_KEY")
model = os.getenv("OPENROUTER_MODEL")

print("=" * 60)
print("Testing Refactored OpenRouter Client")
print("=" * 60)
print()

# Check configuration
print("Configuration:")
print(f"  API Key: {api_key[:20]}..." if api_key else "  API Key: NOT FOUND")
print(f"  Model: {model}")
print()

if not api_key:
    print("❌ ERROR: OPENROUTER_API_KEY not found in .env")
    sys.exit(1)

print("Testing API call...")
print()

try:
    # Initialize client
    client = LLMClient(api_key=api_key, model=model)
    
    # Test text mode
    print("Test 1: Text Mode Response")
    print("-" * 60)
    response = client.analyze_message(
        system_prompt="You are a helpful assistant.",
        user_message="Say 'Hello, OpenRouter is working!' in one sentence.",
        json_mode=False
    )
    print(f"✅ Response: {response}")
    print()
    
    # Test JSON mode
    print("Test 2: JSON Mode Response")
    print("-" * 60)
    response_json = client.analyze_message(
        system_prompt="You are a JSON generator. Respond only with valid JSON.",
        user_message='Generate JSON: {"status": "working", "message": "OpenRouter connected"}',
        json_mode=True
    )
    print(f"✅ Response: {response_json}")
    print()
    
    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print()
    print("Your OpenRouter client is working correctly!")
    print()
    print("Next steps:")
    print("1. Stop old backend (Ctrl+C)")
    print("2. Start backend: cd backend && .\\run_full.bat")
    print("3. Start frontend: cd frontend && npm run dev")
    print("4. Open: http://localhost:5173")
    print()
    
except LLMAPIError as e:
    print("=" * 60)
    print("❌ FAILED!")
    print("=" * 60)
    print()
    print(f"Error: {str(e)}")
    print()
    
    if "401" in str(e) or "Unauthorized" in str(e):
        print("Issue: Invalid API key")
        print("Solution: Check your OpenRouter key at https://openrouter.ai/keys")
    elif "404" in str(e):
        print("Issue: Model not found")
        print("Solution: Check model name in .env")
    elif "402" in str(e) or "insufficient" in str(e).lower():
        print("Issue: No credits")
        print("Solution: Add credits at https://openrouter.ai/credits")
    elif "429" in str(e):
        print("Issue: Rate limit")
        print("Solution: Wait a few seconds and try again")
    else:
        print("Issue: Unknown error")
        print("Solution: Check the error message above")
    print()
    sys.exit(1)

except Exception as e:
    print("=" * 60)
    print("❌ UNEXPECTED ERROR!")
    print("=" * 60)
    print()
    print(f"Error: {str(e)}")
    print()
    sys.exit(1)

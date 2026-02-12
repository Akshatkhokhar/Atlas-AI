"""
Direct test without .env caching
"""
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Your OpenRouter credentials from environment
API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

if not API_KEY:
    print("❌ ERROR: OPENROUTER_API_KEY not found in .env file")
    print("Please add your API key to backend/.env")
    exit(1)

print("=" * 60)
print("Testing OpenRouter API - Direct Test")
print("=" * 60)
print()
print(f"API Key: {API_KEY[:20]}...")
print(f"Model: {MODEL}")
print()

try:
    # Initialize OpenRouter client
    client = OpenAI(
        api_key=API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )
    
    print("Making API call...")
    
    # Test call
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": "Say 'Hello!' in one word."}
        ],
        max_tokens=10
    )
    
    reply = response.choices[0].message.content
    
    print()
    print("=" * 60)
    print("✅ SUCCESS!")
    print("=" * 60)
    print()
    print(f"AI Response: {reply}")
    print()
    print("✅ Your OpenRouter API key is working!")
    print("✅ Model is accessible!")
    print()
    print("Your system is ready to use!")
    print()
    
except Exception as e:
    print()
    print("=" * 60)
    print("❌ FAILED!")
    print("=" * 60)
    print()
    print(f"Error: {str(e)}")
    print()
    
    error_str = str(e)
    
    if "401" in error_str or "Unauthorized" in error_str:
        print("❌ Issue: Invalid API key")
        print("   Your OpenRouter key is not valid or expired")
        print("   Get a new key: https://openrouter.ai/keys")
    elif "404" in error_str:
        print("❌ Issue: Model not found")
        print("   Try: openai/gpt-3.5-turbo")
    elif "402" in error_str or "insufficient" in error_str.lower():
        print("❌ Issue: No credits")
        print("   Add credits: https://openrouter.ai/credits")
    elif "429" in error_str:
        print("❌ Issue: Rate limit")
        print("   Wait a few seconds and try again")
    else:
        print("❌ Issue: Unknown error")
        print("   Check the error message above")
    print()

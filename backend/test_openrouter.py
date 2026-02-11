"""
Test OpenRouter API connection
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL")

print("=" * 60)
print("Testing OpenRouter API Connection")
print("=" * 60)
print()

# Check configuration
print("Configuration:")
print(f"  API Key: {api_key[:20]}..." if api_key else "  API Key: NOT FOUND")
print(f"  Model: {model}")
print()

# Detect API type
if api_key and api_key.startswith("sk-or-"):
    print("✅ Detected: OpenRouter API key")
    base_url = "https://openrouter.ai/api/v1"
elif api_key and api_key.startswith("sk-"):
    print("✅ Detected: OpenAI API key")
    base_url = None
else:
    print("❌ Invalid API key format")
    exit(1)

print()
print("Testing API call...")
print()

try:
    # Initialize client
    if base_url:
        client = OpenAI(api_key=api_key, base_url=base_url)
    else:
        client = OpenAI(api_key=api_key)
    
    # Make test call
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello, I am working!' in one sentence."}
        ],
        temperature=0.7,
        max_tokens=50
    )
    
    # Extract response
    reply = response.choices[0].message.content
    
    print("=" * 60)
    print("✅ SUCCESS!")
    print("=" * 60)
    print()
    print(f"AI Response: {reply}")
    print()
    print("Your API key is working correctly!")
    print()
    print("Next steps:")
    print("1. Start backend: cd backend && .\\run_full.bat")
    print("2. Start frontend: cd frontend && npm run dev")
    print("3. Open: http://localhost:5173")
    print()
    
except Exception as e:
    print("=" * 60)
    print("❌ FAILED!")
    print("=" * 60)
    print()
    print(f"Error: {str(e)}")
    print()
    
    if "401" in str(e):
        print("Issue: Invalid API key")
        print("Solution: Check your API key at https://openrouter.ai/keys")
    elif "404" in str(e):
        print("Issue: Model not found")
        print("Solution: Check model name. Try: openai/gpt-4o-mini")
    elif "429" in str(e):
        print("Issue: Rate limit or no credits")
        print("Solution: Check your credits at https://openrouter.ai/credits")
    else:
        print("Issue: Unknown error")
        print("Solution: Check the error message above")
    print()

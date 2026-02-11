"""
Example usage of the Memory Extraction Engine API.
Make sure the server is running: uvicorn app.main:app --reload
"""
import requests
import json


def test_extraction(message: str):
    """Test the memory extraction endpoint with a message."""
    url = "http://localhost:8000/extract-memory"
    
    payload = {"message": message}
    
    print(f"\n{'='*60}")
    print(f"Testing: {message}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        print(f"\nResponse:")
        print(json.dumps(result, indent=2))
        
        if result["should_store"]:
            print(f"\n✓ Should store {len(result['memories'])} memory(ies)")
            for memory in result["memories"]:
                print(f"  - {memory['type']}: {memory['key']} = {memory['value']} "
                      f"(confidence: {memory['confidence']})")
        else:
            print("\n✗ Should NOT store (no long-term memory detected)")
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error: {str(e)}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")


def main():
    """Run example tests."""
    print("\n" + "="*60)
    print("Memory Extraction Engine - Example Usage")
    print("="*60)
    print("\nMake sure the server is running:")
    print("  uvicorn app.main:app --reload")
    print()
    
    # Test 1: Preference
    test_extraction("I prefer calls after 11 AM")
    
    # Test 2: Constraint
    test_extraction("I never work on weekends")
    
    # Test 3: Commitment
    test_extraction("I will review this monthly")
    
    # Test 4: Fact
    test_extraction("I am allergic to peanuts")
    
    # Test 5: Multiple memories
    test_extraction("I'm allergic to peanuts and I always use Python for backend work")
    
    # Test 6: No memory (greeting)
    test_extraction("Hello, how are you?")
    
    # Test 7: No memory (question)
    test_extraction("What's the weather like today?")
    
    # Test 8: No memory (temporary emotion)
    test_extraction("I'm feeling happy today!")
    
    print("\n" + "="*60)
    print("✅ Example tests completed!")
    print("="*60)
    print()


if __name__ == "__main__":
    main()

"""
Test the conversation history endpoint
"""
import requests
import json

def test_history_endpoint():
    """Test if the history endpoint works"""
    try:
        url = "http://localhost:8000/conversation/history?user_id=demo_user"
        print(f"Testing: {url}")
        
        response = requests.get(url)
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✓ Success!")
            print(f"Conversation ID: {data.get('conversation_id')}")
            print(f"Number of turns: {len(data.get('turns', []))}")
            
            if data.get('turns'):
                print("\nTurns:")
                for i, turn in enumerate(data['turns'], 1):
                    print(f"  {i}. [{turn['role']}] {turn['content'][:50]}...")
            else:
                print("\n⚠ No turns found in database")
        else:
            print(f"\n✗ Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Cannot connect to backend. Is it running on port 8000?")
    except Exception as e:
        print(f"\n✗ Error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Conversation History Endpoint")
    print("=" * 60)
    test_history_endpoint()

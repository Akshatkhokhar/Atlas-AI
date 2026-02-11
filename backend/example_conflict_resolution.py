"""
Example usage of the Memory Conflict Resolution Engine API.
Make sure the server is running: uvicorn app.main:app --reload
"""
import requests
import json


def test_conflict_resolution(new_memories, existing_memories, description):
    """Test the conflict resolution endpoint."""
    url = "http://localhost:8000/resolve-conflicts"
    
    payload = {
        "new_memories": new_memories,
        "existing_memories": existing_memories
    }
    
    print(f"\n{'='*60}")
    print(f"Testing: {description}")
    print(f"{'='*60}")
    print(f"\nNew memories: {len(new_memories)}")
    print(f"Existing memories: {len(existing_memories)}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        print(f"\nResponse:")
        print(json.dumps(result, indent=2))
        
        print(f"\n✓ Generated {len(result['actions'])} action(s):")
        for action in result["actions"]:
            target = f" (target: {action['target_memory_id']})" if action['target_memory_id'] else ""
            print(f"  - {action['action'].upper()}: {action['memory']['key']}{target}")
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error: {str(e)}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")


def main():
    """Run example tests."""
    print("\n" + "="*60)
    print("Memory Conflict Resolution Engine - Example Usage")
    print("="*60)
    print("\nMake sure the server is running:")
    print("  uvicorn app.main:app --reload")
    print()
    
    # Example 1: Insert new memory (no conflicts)
    test_conflict_resolution(
        new_memories=[
            {
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9
            }
        ],
        existing_memories=[],
        description="Insert new memory (no existing memories)"
    )
    
    # Example 2: Update existing memory (duplicate)
    test_conflict_resolution(
        new_memories=[
            {
                "type": "preference",
                "key": "call_time",
                "value": "after 2 PM",
                "confidence": 0.95
            }
        ],
        existing_memories=[
            {
                "id": "mem_123",
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9
            }
        ],
        description="Update existing memory (same type + key)"
    )
    
    # Example 3: Discard low confidence
    test_conflict_resolution(
        new_memories=[
            {
                "type": "preference",
                "key": "uncertain_pref",
                "value": "maybe something",
                "confidence": 0.3
            }
        ],
        existing_memories=[],
        description="Discard low confidence memory"
    )
    
    # Example 4: Contradiction (requires real LLM)
    test_conflict_resolution(
        new_memories=[
            {
                "type": "constraint",
                "key": "weekend_work_new",
                "value": "I work on weekends now",
                "confidence": 0.9
            }
        ],
        existing_memories=[
            {
                "id": "mem_456",
                "type": "constraint",
                "key": "weekend_work",
                "value": "I never work on weekends",
                "confidence": 0.85
            }
        ],
        description="Contradiction detection (deactivate + insert)"
    )
    
    # Example 5: Multiple new memories
    test_conflict_resolution(
        new_memories=[
            {
                "type": "preference",
                "key": "meeting_time",
                "value": "mornings only",
                "confidence": 0.85
            },
            {
                "type": "fact",
                "key": "location",
                "value": "based in New York",
                "confidence": 0.95
            },
            {
                "type": "commitment",
                "key": "weekly_review",
                "value": "review every Monday",
                "confidence": 0.9
            }
        ],
        existing_memories=[],
        description="Multiple new memories (batch processing)"
    )
    
    # Example 6: Mix of actions
    test_conflict_resolution(
        new_memories=[
            {
                "type": "preference",
                "key": "call_time",
                "value": "after 3 PM",
                "confidence": 0.92
            },
            {
                "type": "preference",
                "key": "new_pref",
                "value": "something new",
                "confidence": 0.88
            },
            {
                "type": "preference",
                "key": "low_conf",
                "value": "uncertain",
                "confidence": 0.2
            }
        ],
        existing_memories=[
            {
                "id": "mem_123",
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9
            }
        ],
        description="Mix of actions (update, insert, discard)"
    )
    
    print("\n" + "="*60)
    print("✅ Example tests completed!")
    print("="*60)
    print()


if __name__ == "__main__":
    main()

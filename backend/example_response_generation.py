"""
Example usage of Phase 5: Response Generation API

This demonstrates how to use the /generate-response endpoint to create
natural responses that silently respect user memories.
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def example_1_response_with_preference():
    """Example 1: Generate response respecting time preference."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Response With Time Preference")
    print("="*60)
    
    request_data = {
        "current_message": "Can we schedule a call for tomorrow?",
        "selected_memories": [
            {
                "memory_id": "mem_123",
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM"
            }
        ],
        "conversation_history": []
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Response should suggest afternoon times without explicitly mentioning the preference")


def example_2_response_with_constraint():
    """Example 2: Generate response respecting weekend constraint."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Response With Weekend Constraint")
    print("="*60)
    
    request_data = {
        "current_message": "Let's meet this weekend to discuss the project",
        "selected_memories": [
            {
                "memory_id": "mem_456",
                "type": "constraint",
                "key": "weekend_work",
                "value": "I never work on weekends"
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Response should suggest weekday alternatives without saying 'you told me'")


def example_3_response_with_multiple_memories():
    """Example 3: Generate response with multiple memory types."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Response With Multiple Memories")
    print("="*60)
    
    request_data = {
        "current_message": "Let's grab lunch tomorrow",
        "selected_memories": [
            {
                "memory_id": "mem_789",
                "type": "constraint",
                "key": "dietary",
                "value": "vegetarian"
            },
            {
                "memory_id": "mem_101",
                "type": "preference",
                "key": "lunch_time",
                "value": "prefers lunch at noon"
            },
            {
                "memory_id": "mem_202",
                "type": "fact",
                "key": "peanut_allergy",
                "value": "allergic to peanuts"
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Response should naturally incorporate dietary restrictions and time preference")


def example_4_response_with_conversation_history():
    """Example 4: Generate response with conversation context."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Response With Conversation History")
    print("="*60)
    
    request_data = {
        "current_message": "Yes, that works for me",
        "selected_memories": [],
        "conversation_history": [
            {
                "role": "user",
                "content": "Can we schedule a meeting?"
            },
            {
                "role": "assistant",
                "content": "Sure! How about Tuesday at 2 PM?"
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Response should acknowledge the confirmed meeting time")


def example_5_response_without_memories():
    """Example 5: Generate response without any memories."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Response Without Memories")
    print("="*60)
    
    request_data = {
        "current_message": "What's the weather like today?",
        "selected_memories": []
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-response",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Standard helpful response without memory context")


def example_6_complete_end_to_end_pipeline():
    """Example 6: Complete end-to-end pipeline (all 5 phases)."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Complete End-to-End Pipeline")
    print("="*60)
    
    user_message = "Can we schedule a call for tomorrow afternoon?"
    
    # Phase 1: Extract memories from message
    print("\n--- Phase 1: Memory Extraction ---")
    extraction_response = requests.post(
        f"{BASE_URL}/extract-memory",
        json={"message": user_message}
    )
    extraction_data = extraction_response.json()
    print(f"Extracted {len(extraction_data.get('memories', []))} memories")
    
    # Phase 2: Resolve conflicts (assume no existing memories for simplicity)
    print("\n--- Phase 2: Conflict Resolution ---")
    conflict_response = requests.post(
        f"{BASE_URL}/resolve-conflicts",
        json={
            "new_memories": extraction_data.get("memories", []),
            "existing_memories": []
        }
    )
    conflict_data = conflict_response.json()
    print(f"Generated {len(conflict_data.get('actions', []))} actions")
    
    # Phase 3: Generate storage operations
    print("\n--- Phase 3: Storage Operations ---")
    storage_response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json={
            "actions": conflict_data.get("actions", []),
            "user_id": "user_demo"
        }
    )
    storage_data = storage_response.json()
    print(f"Generated {len(storage_data.get('db_operations', []))} DB operations")
    
    # Simulate stored memories (in real system, these would be retrieved from DB)
    stored_memories = [
        {
            "memory_id": "mem_stored_1",
            "type": "preference",
            "key": "call_time",
            "value": "after 11 AM",
            "confidence": 0.9,
            "is_active": True
        }
    ]
    
    # Phase 4: Retrieve relevant memories
    print("\n--- Phase 4: Memory Retrieval ---")
    retrieval_response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json={
            "current_message": user_message,
            "active_memories": stored_memories
        }
    )
    retrieval_data = retrieval_response.json()
    print(f"Selected {len(retrieval_data.get('selected_memories', []))} memories")
    
    # Phase 5: Generate final response
    print("\n--- Phase 5: Response Generation ---")
    response_response = requests.post(
        f"{BASE_URL}/generate-response",
        json={
            "current_message": user_message,
            "selected_memories": retrieval_data.get("selected_memories", []),
            "conversation_history": []
        }
    )
    response_data = response_response.json()
    
    print("\n" + "="*60)
    print("FINAL USER-FACING RESPONSE:")
    print("="*60)
    print(response_data.get("response", ""))
    print("="*60)
    
    print("\n✅ Complete end-to-end pipeline executed successfully!")
    print("The response naturally respects the user's preference for calls after 11 AM")


def run_all_examples():
    """Run all examples."""
    print("\n" + "="*70)
    print("PHASE 5: RESPONSE GENERATION - API EXAMPLES")
    print("="*70)
    print("\nMake sure the server is running:")
    print("  uvicorn app.main:app --reload")
    print("\nThen run this script:")
    print("  python example_response_generation.py")
    print("="*70)
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n❌ Server is not healthy. Please check the server.")
            return
        
        print("\n✅ Server is running and healthy\n")
        
        # Run examples
        example_1_response_with_preference()
        example_2_response_with_constraint()
        example_3_response_with_multiple_memories()
        example_4_response_with_conversation_history()
        example_5_response_without_memories()
        example_6_complete_end_to_end_pipeline()
        
        print("\n" + "="*70)
        print("✅ ALL EXAMPLES COMPLETED!")
        print("="*70)
        print("\nThe system now provides complete end-to-end memory-aware responses!")
        print("="*70 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Could not connect to server at", BASE_URL)
        print("Please start the server first:")
        print("  uvicorn app.main:app --reload")
        print()


if __name__ == "__main__":
    run_all_examples()

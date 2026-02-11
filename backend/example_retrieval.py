"""
Example usage of Phase 4: Memory Retrieval and Response Conditioning API

This demonstrates how to use the /retrieve-memories endpoint to select
the most relevant memories for influencing the AI's response.
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def example_1_relevant_preference():
    """Example 1: Retrieve relevant preference for scheduling."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Relevant Preference for Scheduling")
    print("="*60)
    
    request_data = {
        "current_message": "Can we schedule a call for tomorrow?",
        "active_memories": [
            {
                "memory_id": "mem_123",
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9,
                "is_active": True
            },
            {
                "memory_id": "mem_456",
                "type": "fact",
                "key": "location",
                "value": "lives in New York",
                "confidence": 0.95,
                "is_active": True
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: call_time preference should be selected (relevant to scheduling)")


def example_2_constraint_priority():
    """Example 2: Constraint takes priority over preference."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Constraint Priority")
    print("="*60)
    
    request_data = {
        "current_message": "Let's meet this weekend",
        "active_memories": [
            {
                "memory_id": "mem_789",
                "type": "constraint",
                "key": "weekend_work",
                "value": "I never work on weekends",
                "confidence": 0.85,
                "is_active": True
            },
            {
                "memory_id": "mem_101",
                "type": "preference",
                "key": "meeting_location",
                "value": "prefers coffee shops",
                "confidence": 0.9,
                "is_active": True
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Constraint should be selected first (higher priority)")


def example_3_no_relevant_memories():
    """Example 3: No relevant memories for unrelated message."""
    print("\n" + "="*60)
    print("EXAMPLE 3: No Relevant Memories")
    print("="*60)
    
    request_data = {
        "current_message": "What's the weather like?",
        "active_memories": [
            {
                "memory_id": "mem_111",
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9,
                "is_active": True
            },
            {
                "memory_id": "mem_222",
                "type": "fact",
                "key": "peanut_allergy",
                "value": "allergic to peanuts",
                "confidence": 0.95,
                "is_active": True
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Empty list (no memories relevant to weather)")


def example_4_multiple_relevant_memories():
    """Example 4: Multiple relevant memories selected."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Multiple Relevant Memories")
    print("="*60)
    
    request_data = {
        "current_message": "Let's grab lunch tomorrow",
        "active_memories": [
            {
                "memory_id": "mem_333",
                "type": "constraint",
                "key": "dietary_restriction",
                "value": "vegetarian",
                "confidence": 0.95,
                "is_active": True
            },
            {
                "memory_id": "mem_444",
                "type": "preference",
                "key": "lunch_time",
                "value": "prefers lunch at noon",
                "confidence": 0.85,
                "is_active": True
            },
            {
                "memory_id": "mem_555",
                "type": "fact",
                "key": "peanut_allergy",
                "value": "allergic to peanuts",
                "confidence": 0.9,
                "is_active": True
            },
            {
                "memory_id": "mem_666",
                "type": "preference",
                "key": "restaurant_type",
                "value": "likes Italian food",
                "confidence": 0.8,
                "is_active": True
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Multiple memories related to lunch (dietary, time, allergies)")


def example_5_inactive_filtered():
    """Example 5: Inactive memories are filtered out."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Inactive Memories Filtered")
    print("="*60)
    
    request_data = {
        "current_message": "Can we schedule a call?",
        "active_memories": [
            {
                "memory_id": "mem_777",
                "type": "preference",
                "key": "call_time_old",
                "value": "after 9 AM",
                "confidence": 0.8,
                "is_active": False  # Inactive
            },
            {
                "memory_id": "mem_888",
                "type": "preference",
                "key": "call_time_new",
                "value": "after 11 AM",
                "confidence": 0.9,
                "is_active": True  # Active
            }
        ]
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: Only active memory (call_time_new) should be selected")


def example_6_complete_pipeline():
    """Example 6: Complete pipeline from Phase 1 → 2 → 3 → 4."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Complete Pipeline (Phase 1 → 2 → 3 → 4)")
    print("="*60)
    
    # Phase 1: Extract memories
    print("\n--- Phase 1: Memory Extraction ---")
    extraction_request = {
        "message": "I prefer calls after 11 AM"
    }
    
    extraction_response = requests.post(
        f"{BASE_URL}/extract-memory",
        json=extraction_request
    )
    extraction_data = extraction_response.json()
    print("Extracted memories:", len(extraction_data.get("memories", [])))
    
    # Phase 2: Resolve conflicts (assume no existing memories)
    print("\n--- Phase 2: Conflict Resolution ---")
    conflict_request = {
        "new_memories": extraction_data.get("memories", []),
        "existing_memories": []
    }
    
    conflict_response = requests.post(
        f"{BASE_URL}/resolve-conflicts",
        json=conflict_request
    )
    conflict_data = conflict_response.json()
    print("Actions generated:", len(conflict_data.get("actions", [])))
    
    # Phase 3: Generate storage operations
    print("\n--- Phase 3: Storage Operations ---")
    storage_request = {
        "actions": conflict_data.get("actions", []),
        "user_id": "user_pipeline_test"
    }
    
    storage_response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=storage_request
    )
    storage_data = storage_response.json()
    print("DB operations:", len(storage_data.get("db_operations", [])))
    
    # Simulate stored memories (in real system, these would be in DB)
    stored_memories = [
        {
            "memory_id": "mem_stored_123",
            "type": "preference",
            "key": "call_time",
            "value": "after 11 AM",
            "confidence": 0.9,
            "is_active": True
        }
    ]
    
    # Phase 4: Retrieve relevant memories
    print("\n--- Phase 4: Memory Retrieval ---")
    retrieval_request = {
        "current_message": "Can we schedule a call for tomorrow?",
        "active_memories": stored_memories
    }
    
    retrieval_response = requests.post(
        f"{BASE_URL}/retrieve-memories",
        json=retrieval_request
    )
    retrieval_data = retrieval_response.json()
    
    print("\nFinal Response:")
    print(json.dumps(retrieval_data, indent=2))
    print("\n✅ Complete pipeline executed successfully!")


def run_all_examples():
    """Run all examples."""
    print("\n" + "="*70)
    print("PHASE 4: MEMORY RETRIEVAL - API EXAMPLES")
    print("="*70)
    print("\nMake sure the server is running:")
    print("  uvicorn app.main:app --reload")
    print("\nThen run this script:")
    print("  python example_retrieval.py")
    print("="*70)
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n❌ Server is not healthy. Please check the server.")
            return
        
        print("\n✅ Server is running and healthy\n")
        
        # Run examples
        example_1_relevant_preference()
        example_2_constraint_priority()
        example_3_no_relevant_memories()
        example_4_multiple_relevant_memories()
        example_5_inactive_filtered()
        example_6_complete_pipeline()
        
        print("\n" + "="*70)
        print("✅ ALL EXAMPLES COMPLETED!")
        print("="*70 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Could not connect to server at", BASE_URL)
        print("Please start the server first:")
        print("  uvicorn app.main:app --reload")
        print()


if __name__ == "__main__":
    run_all_examples()

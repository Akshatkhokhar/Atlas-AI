"""
Example usage of Phase 3: Database Write Agent API

This demonstrates how to use the /generate-storage-operations endpoint
to convert Phase 2 actions into database operations.
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def example_1_insert_new_memory():
    """Example 1: Insert a new memory."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Insert New Memory")
    print("="*60)
    
    request_data = {
        "actions": [
            {
                "action": "insert",
                "memory": {
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9
                },
                "target_memory_id": None
            }
        ],
        "user_id": "user_123",
        "conversation_id": "conv_456"
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: INSERT_MEMORY operation with is_active=true")


def example_2_update_existing_memory():
    """Example 2: Update an existing memory."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Update Existing Memory")
    print("="*60)
    
    request_data = {
        "actions": [
            {
                "action": "update",
                "memory": {
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 2 PM",
                    "confidence": 0.95
                },
                "target_memory_id": "mem_123"
            }
        ],
        "user_id": "user_123"
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: UPDATE_MEMORY operation with memory_id=mem_123")


def example_3_deactivate_memory():
    """Example 3: Deactivate an old memory."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Deactivate Memory")
    print("="*60)
    
    request_data = {
        "actions": [
            {
                "action": "deactivate",
                "memory": {
                    "type": "constraint",
                    "key": "weekend_work",
                    "value": "I never work on weekends",
                    "confidence": 0.85
                },
                "target_memory_id": "mem_456"
            }
        ],
        "user_id": "user_789"
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: DEACTIVATE_MEMORY operation with is_active=false")


def example_4_discard_low_confidence():
    """Example 4: Discard low confidence memory."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Discard Low Confidence Memory")
    print("="*60)
    
    request_data = {
        "actions": [
            {
                "action": "discard",
                "memory": {
                    "type": "preference",
                    "key": "uncertain",
                    "value": "maybe",
                    "confidence": 0.3
                },
                "target_memory_id": None
            }
        ],
        "user_id": "user_999"
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: NO_OP operation with data=null")


def example_5_contradiction_scenario():
    """Example 5: Contradiction (deactivate + insert)."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Contradiction Scenario")
    print("="*60)
    
    request_data = {
        "actions": [
            {
                "action": "deactivate",
                "memory": {
                    "type": "constraint",
                    "key": "weekend_work_old",
                    "value": "I never work on weekends",
                    "confidence": 0.85
                },
                "target_memory_id": "mem_old_123"
            },
            {
                "action": "insert",
                "memory": {
                    "type": "constraint",
                    "key": "weekend_work_new",
                    "value": "I work on weekends now",
                    "confidence": 0.9
                },
                "target_memory_id": None
            }
        ],
        "user_id": "user_contradiction"
    }
    
    print("\nRequest:")
    print(json.dumps(request_data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=request_data
    )
    
    print("\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print("\nExpected: 2 operations - DEACTIVATE_MEMORY + INSERT_MEMORY")


def example_6_complete_pipeline():
    """Example 6: Complete pipeline from Phase 1 → Phase 2 → Phase 3."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Complete Pipeline (Phase 1 → 2 → 3)")
    print("="*60)
    
    # Phase 1: Extract memories
    print("\n--- Phase 1: Memory Extraction ---")
    extraction_request = {
        "message": "I prefer calls after 11 AM and I'm allergic to peanuts"
    }
    
    print("Request:")
    print(json.dumps(extraction_request, indent=2))
    
    extraction_response = requests.post(
        f"{BASE_URL}/extract-memory",
        json=extraction_request
    )
    
    print("\nResponse:")
    extraction_data = extraction_response.json()
    print(json.dumps(extraction_data, indent=2))
    
    if not extraction_data.get("should_store"):
        print("\nNo memories to store, stopping pipeline")
        return
    
    # Phase 2: Resolve conflicts
    print("\n--- Phase 2: Conflict Resolution ---")
    conflict_request = {
        "new_memories": extraction_data["memories"],
        "existing_memories": []  # Assume no existing memories
    }
    
    print("Request:")
    print(json.dumps(conflict_request, indent=2))
    
    conflict_response = requests.post(
        f"{BASE_URL}/resolve-conflicts",
        json=conflict_request
    )
    
    print("\nResponse:")
    conflict_data = conflict_response.json()
    print(json.dumps(conflict_data, indent=2))
    
    # Phase 3: Generate storage operations
    print("\n--- Phase 3: Storage Operations ---")
    storage_request = {
        "actions": conflict_data["actions"],
        "user_id": "user_pipeline_test",
        "conversation_id": "conv_pipeline_test"
    }
    
    print("Request:")
    print(json.dumps(storage_request, indent=2))
    
    storage_response = requests.post(
        f"{BASE_URL}/generate-storage-operations",
        json=storage_request
    )
    
    print("\nResponse:")
    print(json.dumps(storage_response.json(), indent=2))
    
    print("\n✅ Complete pipeline executed successfully!")


def run_all_examples():
    """Run all examples."""
    print("\n" + "="*70)
    print("PHASE 3: DATABASE WRITE AGENT - API EXAMPLES")
    print("="*70)
    print("\nMake sure the server is running:")
    print("  uvicorn app.main:app --reload")
    print("\nThen run this script:")
    print("  python example_storage.py")
    print("="*70)
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("\n❌ Server is not healthy. Please check the server.")
            return
        
        print("\n✅ Server is running and healthy\n")
        
        # Run examples
        example_1_insert_new_memory()
        example_2_update_existing_memory()
        example_3_deactivate_memory()
        example_4_discard_low_confidence()
        example_5_contradiction_scenario()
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

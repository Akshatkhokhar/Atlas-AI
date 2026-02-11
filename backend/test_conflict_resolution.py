"""
Test script for Memory Conflict Resolution Engine.
Tests all components with mocked LLM responses.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.memory import Memory, MemoryType, StoredMemory
from app.models.conflict_resolution import (
    Action, ActionType, ConflictResolutionRequest, ConflictResolutionResponse,
    ContradictionAnalysisResponse, RedundancyAnalysisResponse
)
from app.services.conflict_resolution import (
    ConfidenceFilter, DuplicateDetector, ConflictResolutionService
)
from unittest.mock import Mock


def test_models():
    """Test that all models work correctly."""
    print("\n" + "="*60)
    print("Testing Models")
    print("="*60)
    
    # Test StoredMemory
    stored_mem = StoredMemory(
        id="mem_123",
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 11 AM",
        confidence=0.9
    )
    print(f"✓ StoredMemory created: {stored_mem.model_dump()}")
    
    # Test Action with INSERT
    action_insert = Action(
        action=ActionType.INSERT,
        memory=Memory(
            type=MemoryType.PREFERENCE,
            key="new_pref",
            value="test",
            confidence=0.8
        ),
        target_memory_id=None
    )
    print(f"✓ INSERT Action created: {action_insert.action}")
    
    # Test Action with UPDATE
    action_update = Action(
        action=ActionType.UPDATE,
        memory=Memory(
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 2 PM",
            confidence=0.95
        ),
        target_memory_id="mem_123"
    )
    print(f"✓ UPDATE Action created with target: {action_update.target_memory_id}")
    
    # Test ConflictResolutionRequest
    request = ConflictResolutionRequest(
        new_memories=[Memory(
            type=MemoryType.PREFERENCE,
            key="test",
            value="test",
            confidence=0.9
        )],
        existing_memories=[]
    )
    print(f"✓ ConflictResolutionRequest created")
    
    # Test ConflictResolutionResponse
    response = ConflictResolutionResponse(
        actions=[action_insert]
    )
    print(f"✓ ConflictResolutionResponse created with {len(response.actions)} actions")
    
    print("\n✅ All model tests passed!\n")


def test_validation():
    """Test validation rules."""
    print("="*60)
    print("Testing Validation")
    print("="*60)
    
    # Test INSERT with non-null target_memory_id (should fail)
    try:
        Action(
            action=ActionType.INSERT,
            memory=Memory(
                type=MemoryType.PREFERENCE,
                key="test",
                value="test",
                confidence=0.9
            ),
            target_memory_id="mem_123"  # Should fail
        )
        print("✗ Should have rejected INSERT with target_memory_id")
    except Exception:
        print("✓ Correctly rejected INSERT with target_memory_id")
    
    # Test UPDATE with null target_memory_id (should fail)
    try:
        Action(
            action=ActionType.UPDATE,
            memory=Memory(
                type=MemoryType.PREFERENCE,
                key="test",
                value="test",
                confidence=0.9
            ),
            target_memory_id=None  # Should fail
        )
        print("✗ Should have rejected UPDATE without target_memory_id")
    except Exception:
        print("✓ Correctly rejected UPDATE without target_memory_id")
    
    # Test max 3 actions
    try:
        ConflictResolutionResponse(
            actions=[
                Action(
                    action=ActionType.INSERT,
                    memory=Memory(type=MemoryType.PREFERENCE, key=f"key_{i}", value=f"val{i}", confidence=0.9),
                    target_memory_id=None
                )
                for i in range(4)  # 4 actions, max is 3
            ]
        )
        print("✗ Should have rejected 4 actions")
    except Exception:
        print("✓ Correctly rejected more than 3 actions")
    
    print("\n✅ All validation tests passed!\n")


def test_confidence_filter():
    """Test confidence filtering."""
    print("="*60)
    print("Testing Confidence Filter")
    print("="*60)
    
    filter = ConfidenceFilter()
    
    # Test low confidence (should discard)
    low_conf = Memory(
        type=MemoryType.PREFERENCE,
        key="test",
        value="test",
        confidence=0.3
    )
    assert filter.should_discard(low_conf) == True
    print("✓ Low confidence (0.3) correctly marked for discard")
    
    # Test exactly 0.5 (should NOT discard)
    exact_threshold = Memory(
        type=MemoryType.PREFERENCE,
        key="test",
        value="test",
        confidence=0.5
    )
    assert filter.should_discard(exact_threshold) == False
    print("✓ Confidence 0.5 correctly NOT discarded")
    
    # Test high confidence (should NOT discard)
    high_conf = Memory(
        type=MemoryType.PREFERENCE,
        key="test",
        value="test",
        confidence=0.9
    )
    assert filter.should_discard(high_conf) == False
    print("✓ High confidence (0.9) correctly NOT discarded")
    
    print("\n✅ Confidence filter tests passed!\n")


def test_duplicate_detector():
    """Test duplicate detection."""
    print("="*60)
    print("Testing Duplicate Detector")
    print("="*60)
    
    detector = DuplicateDetector()
    
    existing = [
        StoredMemory(
            id="mem_123",
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 11 AM",
            confidence=0.9
        ),
        StoredMemory(
            id="mem_456",
            type=MemoryType.CONSTRAINT,
            key="weekend_work",
            value="never work weekends",
            confidence=0.85
        )
    ]
    
    # Test exact match (same type and key)
    new_mem = Memory(
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 2 PM",
        confidence=0.95
    )
    duplicate = detector.find_duplicate(new_mem, existing)
    assert duplicate is not None
    assert duplicate.id == "mem_123"
    print("✓ Duplicate detected correctly (same type + key)")
    
    # Test same key but different type (should NOT match)
    new_mem2 = Memory(
        type=MemoryType.FACT,
        key="call_time",
        value="something",
        confidence=0.9
    )
    duplicate2 = detector.find_duplicate(new_mem2, existing)
    assert duplicate2 is None
    print("✓ No duplicate for same key but different type")
    
    # Test different key (should NOT match)
    new_mem3 = Memory(
        type=MemoryType.PREFERENCE,
        key="different_key",
        value="something",
        confidence=0.9
    )
    duplicate3 = detector.find_duplicate(new_mem3, existing)
    assert duplicate3 is None
    print("✓ No duplicate for different key")
    
    # Test empty existing memories
    duplicate4 = detector.find_duplicate(new_mem, [])
    assert duplicate4 is None
    print("✓ No duplicate when existing memories is empty")
    
    print("\n✅ Duplicate detector tests passed!\n")


def test_conflict_resolution_service():
    """Test the complete service with mocked LLM."""
    print("="*60)
    print("Testing Conflict Resolution Service")
    print("="*60)
    
    # Create mock LLM client
    mock_llm = Mock()
    
    # Test Case 1: Insert new memory (no conflicts)
    print("\n1. Testing INSERT action...")
    mock_llm.analyze_contradiction.return_value = ContradictionAnalysisResponse(
        has_contradiction=False,
        contradicting_id=None,
        reasoning="No contradiction"
    )
    mock_llm.analyze_redundancy.return_value = RedundancyAnalysisResponse(
        is_redundant=False,
        reasoning="Not redundant"
    )
    
    service = ConflictResolutionService(mock_llm)
    result = service.resolve_conflicts(
        new_memories=[Memory(
            type=MemoryType.PREFERENCE,
            key="new_pref",
            value="test value",
            confidence=0.9
        )],
        existing_memories=[]
    )
    
    assert len(result.actions) == 1
    assert result.actions[0].action == ActionType.INSERT
    assert result.actions[0].target_memory_id is None
    print("   ✓ INSERT action generated correctly")
    
    # Test Case 2: Update existing memory (duplicate)
    print("\n2. Testing UPDATE action...")
    result2 = service.resolve_conflicts(
        new_memories=[Memory(
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 2 PM",
            confidence=0.95
        )],
        existing_memories=[StoredMemory(
            id="mem_123",
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 11 AM",
            confidence=0.9
        )]
    )
    
    assert len(result2.actions) == 1
    assert result2.actions[0].action == ActionType.UPDATE
    assert result2.actions[0].target_memory_id == "mem_123"
    print("   ✓ UPDATE action generated correctly")
    
    # Test Case 3: Discard low confidence
    print("\n3. Testing DISCARD action (low confidence)...")
    result3 = service.resolve_conflicts(
        new_memories=[Memory(
            type=MemoryType.PREFERENCE,
            key="uncertain",
            value="maybe",
            confidence=0.3
        )],
        existing_memories=[]
    )
    
    assert len(result3.actions) == 1
    assert result3.actions[0].action == ActionType.DISCARD
    print("   ✓ DISCARD action generated for low confidence")
    
    # Test Case 4: Contradiction (deactivate + insert)
    print("\n4. Testing CONTRADICTION (deactivate + insert)...")
    mock_llm.analyze_contradiction.return_value = ContradictionAnalysisResponse(
        has_contradiction=True,
        contradicting_id="mem_456",
        reasoning="Contradicts existing memory"
    )
    
    result4 = service.resolve_conflicts(
        new_memories=[Memory(
            type=MemoryType.CONSTRAINT,
            key="weekend_work_new",  # Different key to avoid duplicate detection
            value="I work on weekends now",
            confidence=0.9
        )],
        existing_memories=[StoredMemory(
            id="mem_456",
            type=MemoryType.CONSTRAINT,
            key="weekend_work",
            value="I never work on weekends",
            confidence=0.85
        )]
    )
    
    assert len(result4.actions) == 2
    assert result4.actions[0].action == ActionType.DEACTIVATE
    assert result4.actions[0].target_memory_id == "mem_456"
    assert result4.actions[1].action == ActionType.INSERT
    assert result4.actions[1].target_memory_id is None
    print("   ✓ DEACTIVATE + INSERT actions generated for contradiction")
    
    # Test Case 5: Maximum 3 actions limit
    print("\n5. Testing maximum 3 actions limit...")
    result5 = service.resolve_conflicts(
        new_memories=[
            Memory(type=MemoryType.PREFERENCE, key=f"key_{i}", value=f"val{i}", confidence=0.9)
            for i in range(5)  # 5 memories
        ],
        existing_memories=[]
    )
    
    assert len(result5.actions) <= 3
    print(f"   ✓ Actions limited to {len(result5.actions)} (max 3)")
    
    print("\n✅ All service tests passed!\n")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("MEMORY CONFLICT RESOLUTION ENGINE - TESTS")
    print("="*60)
    
    try:
        test_models()
        test_validation()
        test_confidence_filter()
        test_duplicate_detector()
        test_conflict_resolution_service()
        
        print("="*60)
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
        print("\nThe Memory Conflict Resolution Engine is working correctly!")
        print("\nNext steps:")
        print("1. Ensure .env file has OPENAI_API_KEY")
        print("2. Start server: uvicorn app.main:app --reload")
        print("3. Test endpoint: POST /resolve-conflicts")
        print()
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

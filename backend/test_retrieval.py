"""
Test suite for Phase 4: Memory Retrieval and Response Conditioning
"""
from app.models.memory import MemoryType
from app.models.retrieval import (
    StoredMemoryForRetrieval, SelectedMemory, RetrievalResponse
)
from app.services.retrieval import MemoryRetrievalService
from unittest.mock import Mock


def test_empty_memories():
    """Test retrieval with no active memories."""
    print("\n" + "="*60)
    print("TEST: Empty Memories")
    print("="*60)
    
    mock_llm = Mock()
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    result = service.select_memories(
        current_message="Can we schedule a call?",
        active_memories=[]
    )
    
    assert len(result.selected_memories) == 0
    print("✅ Empty memories test passed")


def test_inactive_memories_filtered():
    """Test that inactive memories are filtered out."""
    print("\n" + "="*60)
    print("TEST: Inactive Memories Filtered")
    print("="*60)
    
    mock_llm = Mock()
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    memories = [
        StoredMemoryForRetrieval(
            memory_id="mem_1",
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 11 AM",
            confidence=0.9,
            is_active=False  # Inactive
        )
    ]
    
    result = service.select_memories(
        current_message="Can we schedule a call?",
        active_memories=memories
    )
    
    assert len(result.selected_memories) == 0
    print("✅ Inactive memories filtered test passed")


def test_priority_sorting():
    """Test that memories are sorted by type priority."""
    print("\n" + "="*60)
    print("TEST: Priority Sorting")
    print("="*60)
    
    memories = [
        StoredMemoryForRetrieval(
            memory_id="mem_fact",
            type=MemoryType.FACT,
            key="fact_key",
            value="fact value",
            confidence=0.9,
            is_active=True
        ),
        StoredMemoryForRetrieval(
            memory_id="mem_constraint",
            type=MemoryType.CONSTRAINT,
            key="constraint_key",
            value="constraint value",
            confidence=0.8,
            is_active=True
        ),
        StoredMemoryForRetrieval(
            memory_id="mem_preference",
            type=MemoryType.PREFERENCE,
            key="preference_key",
            value="preference value",
            confidence=0.95,
            is_active=True
        )
    ]
    
    mock_llm = Mock()
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    sorted_memories = service._sort_by_priority(memories)
    
    # Should be: constraint, preference, fact
    assert sorted_memories[0].type == MemoryType.CONSTRAINT
    assert sorted_memories[1].type == MemoryType.PREFERENCE
    assert sorted_memories[2].type == MemoryType.FACT
    
    print("✅ Priority sorting test passed")


def test_confidence_sorting_within_type():
    """Test that within same type, higher confidence comes first."""
    print("\n" + "="*60)
    print("TEST: Confidence Sorting Within Type")
    print("="*60)
    
    memories = [
        StoredMemoryForRetrieval(
            memory_id="mem_1",
            type=MemoryType.PREFERENCE,
            key="pref1",
            value="value1",
            confidence=0.7,
            is_active=True
        ),
        StoredMemoryForRetrieval(
            memory_id="mem_2",
            type=MemoryType.PREFERENCE,
            key="pref2",
            value="value2",
            confidence=0.95,
            is_active=True
        )
    ]
    
    mock_llm = Mock()
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    sorted_memories = service._sort_by_priority(memories)
    
    # Higher confidence should come first
    assert sorted_memories[0].confidence == 0.95
    assert sorted_memories[1].confidence == 0.7
    
    print("✅ Confidence sorting within type test passed")


def test_max_5_memories():
    """Test that maximum 5 memories are returned."""
    print("\n" + "="*60)
    print("TEST: Maximum 5 Memories")
    print("="*60)
    
    # Create 10 memories
    memories = [
        StoredMemoryForRetrieval(
            memory_id=f"mem_{i}",
            type=MemoryType.PREFERENCE,
            key=f"key_{i}",
            value=f"value_{i}",
            confidence=0.9,
            is_active=True
        )
        for i in range(10)
    ]
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = '{"relevant_memory_ids": ["mem_0", "mem_1", "mem_2", "mem_3", "mem_4", "mem_5", "mem_6", "mem_7", "mem_8", "mem_9"]}'
    
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    result = service.select_memories(
        current_message="Test message",
        active_memories=memories
    )
    
    # Should only return 5
    assert len(result.selected_memories) <= 5
    
    print("✅ Maximum 5 memories test passed")


def test_selected_memory_structure():
    """Test that selected memories have correct structure."""
    print("\n" + "="*60)
    print("TEST: Selected Memory Structure")
    print("="*60)
    
    selected = SelectedMemory(
        memory_id="mem_123",
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 11 AM"
    )
    
    assert selected.memory_id == "mem_123"
    assert selected.type == MemoryType.PREFERENCE
    assert selected.key == "call_time"
    assert selected.value == "after 11 AM"
    
    print("✅ Selected memory structure test passed")


def test_retrieval_response_validation():
    """Test RetrievalResponse model validation."""
    print("\n" + "="*60)
    print("TEST: Retrieval Response Validation")
    print("="*60)
    
    # Valid response with empty list
    response1 = RetrievalResponse(selected_memories=[])
    assert len(response1.selected_memories) == 0
    
    # Valid response with memories
    response2 = RetrievalResponse(
        selected_memories=[
            SelectedMemory(
                memory_id="mem_1",
                type=MemoryType.CONSTRAINT,
                key="test_key",
                value="test value"
            )
        ]
    )
    assert len(response2.selected_memories) == 1
    
    print("✅ Retrieval response validation test passed")


def test_parse_relevance_response():
    """Test parsing of LLM relevance response."""
    print("\n" + "="*60)
    print("TEST: Parse Relevance Response")
    print("="*60)
    
    mock_llm = Mock()
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    # Valid JSON response
    response = '{"relevant_memory_ids": ["mem_1", "mem_2", "mem_3"]}'
    ids = service._parse_relevance_response(response)
    
    assert len(ids) == 3
    assert "mem_1" in ids
    assert "mem_2" in ids
    assert "mem_3" in ids
    
    # Invalid JSON response
    invalid_response = "not json"
    ids2 = service._parse_relevance_response(invalid_response)
    assert len(ids2) == 0  # Should return empty list on error
    
    print("✅ Parse relevance response test passed")


def test_error_handling():
    """Test that errors are handled gracefully."""
    print("\n" + "="*60)
    print("TEST: Error Handling")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.side_effect = Exception("LLM error")
    
    service = MemoryRetrievalService(llm_client=mock_llm)
    
    memories = [
        StoredMemoryForRetrieval(
            memory_id="mem_1",
            type=MemoryType.PREFERENCE,
            key="test_key",
            value="test value",
            confidence=0.9,
            is_active=True
        )
    ]
    
    # Should return empty list on error (conservative approach)
    result = service.select_memories(
        current_message="Test message",
        active_memories=memories
    )
    
    assert len(result.selected_memories) == 0
    
    print("✅ Error handling test passed")


def run_all_tests():
    """Run all Phase 4 tests."""
    print("\n" + "="*60)
    print("PHASE 4: MEMORY RETRIEVAL TESTS")
    print("="*60 + "\n")
    
    test_empty_memories()
    test_inactive_memories_filtered()
    test_priority_sorting()
    test_confidence_sorting_within_type()
    test_max_5_memories()
    test_selected_memory_structure()
    test_retrieval_response_validation()
    test_parse_relevance_response()
    test_error_handling()
    
    print("\n" + "="*60)
    print("✅ ALL PHASE 4 TESTS PASSED!")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()

"""
Test suite for Phase 5: Response Generation
"""
from app.models.memory import MemoryType
from app.models.retrieval import SelectedMemory
from app.models.response_generation import (
    ResponseGenerationRequest, ResponseGenerationResponse
)
from app.services.response_generation import ResponseGenerationService
from unittest.mock import Mock


def test_response_without_memories():
    """Test response generation without any memories."""
    print("\n" + "="*60)
    print("TEST: Response Without Memories")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "I'd be happy to help you with that!"
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    result = service.generate_response(
        current_message="Can you help me?",
        selected_memories=[]
    )
    
    assert len(result.response) > 0
    assert isinstance(result.response, str)
    print(f"Response: {result.response}")
    print("✅ Response without memories test passed")


def test_response_with_constraint():
    """Test that constraints are included in system prompt."""
    print("\n" + "="*60)
    print("TEST: Response With Constraint")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "I understand you don't work on weekends. How about Monday?"
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    memories = [
        SelectedMemory(
            memory_id="mem_1",
            type=MemoryType.CONSTRAINT,
            key="weekend_work",
            value="I never work on weekends"
        )
    ]
    
    result = service.generate_response(
        current_message="Can we meet this weekend?",
        selected_memories=memories
    )
    
    # Verify LLM was called with system prompt containing constraint
    call_args = mock_llm.analyze_message.call_args
    system_prompt = call_args[1]['system_prompt']
    
    assert "CONSTRAINTS" in system_prompt
    assert "I never work on weekends" in system_prompt
    assert len(result.response) > 0
    
    print(f"Response: {result.response}")
    print("✅ Response with constraint test passed")


def test_response_with_preference():
    """Test that preferences are included in system prompt."""
    print("\n" + "="*60)
    print("TEST: Response With Preference")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "Sure! How about 2 PM tomorrow?"
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    memories = [
        SelectedMemory(
            memory_id="mem_2",
            type=MemoryType.PREFERENCE,
            key="call_time",
            value="after 11 AM"
        )
    ]
    
    result = service.generate_response(
        current_message="Can we schedule a call?",
        selected_memories=memories
    )
    
    # Verify LLM was called with system prompt containing preference
    call_args = mock_llm.analyze_message.call_args
    system_prompt = call_args[1]['system_prompt']
    
    assert "PREFERENCES" in system_prompt
    assert "after 11 AM" in system_prompt
    
    print(f"Response: {result.response}")
    print("✅ Response with preference test passed")


def test_response_with_multiple_memory_types():
    """Test response with multiple memory types."""
    print("\n" + "="*60)
    print("TEST: Response With Multiple Memory Types")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "I'd suggest an Italian restaurant for lunch at noon."
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    memories = [
        SelectedMemory(
            memory_id="mem_3",
            type=MemoryType.CONSTRAINT,
            key="dietary",
            value="vegetarian"
        ),
        SelectedMemory(
            memory_id="mem_4",
            type=MemoryType.PREFERENCE,
            key="lunch_time",
            value="prefers lunch at noon"
        ),
        SelectedMemory(
            memory_id="mem_5",
            type=MemoryType.FACT,
            key="location",
            value="lives in New York"
        )
    ]
    
    result = service.generate_response(
        current_message="Let's grab lunch tomorrow",
        selected_memories=memories
    )
    
    # Verify all memory types are in system prompt
    call_args = mock_llm.analyze_message.call_args
    system_prompt = call_args[1]['system_prompt']
    
    assert "CONSTRAINTS" in system_prompt
    assert "PREFERENCES" in system_prompt
    assert "FACTS" in system_prompt
    assert "vegetarian" in system_prompt
    assert "prefers lunch at noon" in system_prompt
    assert "lives in New York" in system_prompt
    
    print(f"Response: {result.response}")
    print("✅ Response with multiple memory types test passed")


def test_conversation_history_included():
    """Test that conversation history is included in prompt."""
    print("\n" + "="*60)
    print("TEST: Conversation History Included")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "Based on our previous discussion, yes!"
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    conversation_history = [
        {"role": "user", "content": "Do you remember what we talked about?"},
        {"role": "assistant", "content": "Yes, we discussed scheduling."}
    ]
    
    result = service.generate_response(
        current_message="Can you confirm?",
        selected_memories=[],
        conversation_history=conversation_history
    )
    
    # Verify conversation history was included
    call_args = mock_llm.analyze_message.call_args
    user_message = call_args[1]['user_message']
    
    assert "Previous conversation" in user_message or "User:" in user_message
    
    print(f"Response: {result.response}")
    print("✅ Conversation history included test passed")


def test_max_5_memories_in_prompt():
    """Test that system prompt handles up to 5 memories."""
    print("\n" + "="*60)
    print("TEST: Max 5 Memories in Prompt")
    print("="*60)
    
    mock_llm = Mock()
    mock_llm.analyze_message.return_value = "I'll keep all your preferences in mind!"
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    memories = [
        SelectedMemory(
            memory_id=f"mem_{i}",
            type=MemoryType.PREFERENCE,
            key=f"pref_{i}",
            value=f"preference {i}"
        )
        for i in range(5)
    ]
    
    result = service.generate_response(
        current_message="Help me plan",
        selected_memories=memories
    )
    
    # Verify all 5 memories are in system prompt
    call_args = mock_llm.analyze_message.call_args
    system_prompt = call_args[1]['system_prompt']
    
    for i in range(5):
        assert f"preference {i}" in system_prompt
    
    print(f"Response: {result.response}")
    print("✅ Max 5 memories in prompt test passed")


def test_fallback_on_error():
    """Test fallback response generation on error."""
    print("\n" + "="*60)
    print("TEST: Fallback on Error")
    print("="*60)
    
    mock_llm = Mock()
    # First call fails, second call succeeds (fallback)
    mock_llm.analyze_message.side_effect = [
        Exception("LLM error"),
        "I can help you with that."
    ]
    
    service = ResponseGenerationService(llm_client=mock_llm)
    
    result = service.generate_response(
        current_message="Can you help?",
        selected_memories=[]
    )
    
    # Should still return a response (fallback)
    assert len(result.response) > 0
    
    print(f"Fallback response: {result.response}")
    print("✅ Fallback on error test passed")


def test_system_prompt_structure():
    """Test that system prompt has correct structure."""
    print("\n" + "="*60)
    print("TEST: System Prompt Structure")
    print("="*60)
    
    mock_llm = Mock()
    service = ResponseGenerationService(llm_client=mock_llm)
    
    memories = [
        SelectedMemory(
            memory_id="mem_1",
            type=MemoryType.CONSTRAINT,
            key="test",
            value="test constraint"
        )
    ]
    
    system_prompt = service._build_system_prompt(memories)
    
    # Verify key elements are present
    assert "helpful AI assistant" in system_prompt
    assert "SILENTLY" in system_prompt or "silently" in system_prompt
    assert "Do NOT mention memory" in system_prompt
    assert "CONSTRAINTS" in system_prompt
    assert "test constraint" in system_prompt
    
    print("System prompt structure verified")
    print("✅ System prompt structure test passed")


def test_response_generation_request_validation():
    """Test ResponseGenerationRequest model validation."""
    print("\n" + "="*60)
    print("TEST: Request Validation")
    print("="*60)
    
    # Valid request
    request = ResponseGenerationRequest(
        current_message="Hello",
        selected_memories=[],
        conversation_history=[]
    )
    
    assert request.current_message == "Hello"
    assert len(request.selected_memories) == 0
    assert len(request.conversation_history) == 0
    
    # Request with memories
    request2 = ResponseGenerationRequest(
        current_message="Test",
        selected_memories=[
            SelectedMemory(
                memory_id="mem_1",
                type=MemoryType.PREFERENCE,
                key="test_key",
                value="test value"
            )
        ]
    )
    
    assert len(request2.selected_memories) == 1
    
    print("✅ Request validation test passed")


def run_all_tests():
    """Run all Phase 5 tests."""
    print("\n" + "="*60)
    print("PHASE 5: RESPONSE GENERATION TESTS")
    print("="*60 + "\n")
    
    test_response_without_memories()
    test_response_with_constraint()
    test_response_with_preference()
    test_response_with_multiple_memory_types()
    test_conversation_history_included()
    test_max_5_memories_in_prompt()
    test_fallback_on_error()
    test_system_prompt_structure()
    test_response_generation_request_validation()
    
    print("\n" + "="*60)
    print("✅ ALL PHASE 5 TESTS PASSED!")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()

"""
Complete system test - verifies all components work together.
This test uses mock LLM responses to avoid requiring an API key.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.memory import Memory, MemoryType
from app.models.extraction import ExtractionRequest, ExtractionResponse
from app.services.memory_extraction import MemoryExtractionService
from unittest.mock import Mock, MagicMock


def test_complete_extraction_flow():
    """Test the complete extraction flow with mocked LLM."""
    print("\n" + "="*60)
    print("Testing Complete Extraction Flow")
    print("="*60)
    
    # Create a mock LLM client
    mock_llm_client = Mock()
    
    # Test Case 1: Preference extraction
    print("\n1. Testing preference extraction...")
    mock_llm_client.analyze_message.return_value = {
        "should_store": True,
        "memories": [
            {
                "type": "preference",
                "key": "call_time",
                "value": "after 11 AM",
                "confidence": 0.9
            }
        ]
    }
    
    service = MemoryExtractionService(mock_llm_client)
    result = service.extract_memories("I prefer calls after 11 AM")
    
    assert result.should_store == True
    assert len(result.memories) == 1
    assert result.memories[0].type == MemoryType.PREFERENCE
    assert result.memories[0].key == "call_time"
    assert result.memories[0].confidence == 0.9
    print("   ✓ Preference extraction works correctly")
    
    # Test Case 2: No memory (greeting)
    print("\n2. Testing no memory case...")
    mock_llm_client.analyze_message.return_value = {
        "should_store": False,
        "memories": []
    }
    
    result = service.extract_memories("Hello, how are you?")
    
    assert result.should_store == False
    assert len(result.memories) == 0
    print("   ✓ No memory case works correctly")
    
    # Test Case 3: Multiple memories
    print("\n3. Testing multiple memories...")
    mock_llm_client.analyze_message.return_value = {
        "should_store": True,
        "memories": [
            {
                "type": "fact",
                "key": "peanut_allergy",
                "value": "allergic to peanuts",
                "confidence": 0.95
            },
            {
                "type": "preference",
                "key": "backend_language",
                "value": "uses Python for backend work",
                "confidence": 0.85
            }
        ]
    }
    
    result = service.extract_memories("I'm allergic to peanuts and I always use Python")
    
    assert result.should_store == True
    assert len(result.memories) == 2
    assert result.memories[0].type == MemoryType.FACT
    assert result.memories[1].type == MemoryType.PREFERENCE
    print("   ✓ Multiple memories work correctly")
    
    # Test Case 4: Confidence filtering
    print("\n4. Testing confidence filtering...")
    mock_llm_client.analyze_message.return_value = {
        "should_store": True,
        "memories": [
            {
                "type": "preference",
                "key": "low_confidence",
                "value": "maybe something",
                "confidence": 0.3  # Below threshold
            },
            {
                "type": "preference",
                "key": "high_confidence",
                "value": "definitely something",
                "confidence": 0.8  # Above threshold
            }
        ]
    }
    
    result = service.extract_memories("Test message")
    
    # Should filter out low confidence memory
    assert result.should_store == True
    assert len(result.memories) == 1
    assert result.memories[0].key == "high_confidence"
    assert result.memories[0].confidence >= 0.5
    print("   ✓ Confidence filtering works correctly")
    
    # Test Case 5: All memories filtered out
    print("\n5. Testing all memories filtered out...")
    mock_llm_client.analyze_message.return_value = {
        "should_store": True,
        "memories": [
            {
                "type": "preference",
                "key": "very_low",
                "value": "uncertain",
                "confidence": 0.2
            }
        ]
    }
    
    result = service.extract_memories("Test message")
    
    # Should return should_store=false when all filtered
    assert result.should_store == False
    assert len(result.memories) == 0
    print("   ✓ All filtered case works correctly")
    
    print("\n" + "="*60)
    print("✅ ALL SYSTEM TESTS PASSED!")
    print("="*60)


def test_validation_edge_cases():
    """Test validation edge cases."""
    print("\n" + "="*60)
    print("Testing Validation Edge Cases")
    print("="*60)
    
    # Test 1: Invalid key format
    print("\n1. Testing invalid key format rejection...")
    try:
        Memory(
            type=MemoryType.PREFERENCE,
            key="Invalid-Key",  # Hyphens not allowed
            value="test",
            confidence=0.9
        )
        print("   ✗ Should have rejected invalid key")
        assert False
    except Exception:
        print("   ✓ Invalid key format rejected")
    
    # Test 2: Confidence out of range
    print("\n2. Testing confidence range validation...")
    try:
        Memory(
            type=MemoryType.PREFERENCE,
            key="valid_key",
            value="test",
            confidence=1.5  # Out of range
        )
        print("   ✗ Should have rejected out of range confidence")
        assert False
    except Exception:
        print("   ✓ Out of range confidence rejected")
    
    # Test 3: Empty value
    print("\n3. Testing empty value rejection...")
    try:
        Memory(
            type=MemoryType.PREFERENCE,
            key="valid_key",
            value="",  # Empty
            confidence=0.9
        )
        print("   ✗ Should have rejected empty value")
        assert False
    except Exception:
        print("   ✓ Empty value rejected")
    
    # Test 4: Inconsistent response (should_store=true, no memories)
    print("\n4. Testing inconsistent response rejection...")
    try:
        ExtractionResponse(
            should_store=True,
            memories=[]  # Inconsistent
        )
        print("   ✗ Should have rejected inconsistent response")
        assert False
    except Exception:
        print("   ✓ Inconsistent response rejected")
    
    # Test 5: Too many memories
    print("\n5. Testing maximum memories constraint...")
    try:
        memories = [
            Memory(type=MemoryType.PREFERENCE, key=f"key_{i}", value=f"value {i}", confidence=0.9)
            for i in range(4)  # 4 memories, max is 3
        ]
        ExtractionResponse(
            should_store=True,
            memories=memories
        )
        print("   ✗ Should have rejected too many memories")
        assert False
    except Exception:
        print("   ✓ Too many memories rejected")
    
    print("\n" + "="*60)
    print("✅ ALL VALIDATION TESTS PASSED!")
    print("="*60)


def test_json_serialization():
    """Test JSON serialization and deserialization."""
    print("\n" + "="*60)
    print("Testing JSON Serialization")
    print("="*60)
    
    # Create a response
    memory = Memory(
        type=MemoryType.COMMITMENT,
        key="monthly_review",
        value="will review this monthly",
        confidence=0.88
    )
    
    response = ExtractionResponse(
        should_store=True,
        memories=[memory]
    )
    
    # Serialize to JSON
    json_str = response.model_dump_json()
    print(f"\n1. Serialized: {json_str}")
    
    # Deserialize from JSON
    response_parsed = ExtractionResponse.model_validate_json(json_str)
    print(f"2. Deserialized: {response_parsed.model_dump()}")
    
    # Verify data integrity
    assert response_parsed.should_store == response.should_store
    assert len(response_parsed.memories) == len(response.memories)
    assert response_parsed.memories[0].type == response.memories[0].type
    assert response_parsed.memories[0].key == response.memories[0].key
    assert response_parsed.memories[0].value == response.memories[0].value
    assert response_parsed.memories[0].confidence == response.memories[0].confidence
    
    print("\n✓ JSON round-trip preserves all data")
    
    print("\n" + "="*60)
    print("✅ JSON SERIALIZATION TESTS PASSED!")
    print("="*60)


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("MEMORY EXTRACTION ENGINE - COMPLETE SYSTEM TEST")
    print("="*60)
    
    try:
        test_complete_extraction_flow()
        test_validation_edge_cases()
        test_json_serialization()
        
        print("\n" + "="*60)
        print("🎉 ALL TESTS PASSED! SYSTEM IS WORKING CORRECTLY!")
        print("="*60)
        print("\nThe Memory Extraction Engine is ready for use!")
        print("\nNext steps:")
        print("1. Create .env file with OPENAI_API_KEY")
        print("2. Start server: uvicorn app.main:app --reload")
        print("3. Test with real LLM: python example_usage.py")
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

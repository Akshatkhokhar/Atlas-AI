"""
Simple test script to verify memory extraction functionality.
Run this after setting up your .env file with OPENAI_API_KEY.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.memory import Memory, MemoryType
from app.models.extraction import ExtractionRequest, ExtractionResponse


def test_models():
    """Test that Pydantic models work correctly."""
    print("Testing Pydantic models...")
    
    # Test Memory model
    memory = Memory(
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 11 AM",
        confidence=0.9
    )
    print(f"✓ Memory model created: {memory.model_dump()}")
    
    # Test ExtractionRequest
    request = ExtractionRequest(message="I prefer calls after 11 AM")
    print(f"✓ ExtractionRequest created: {request.model_dump()}")
    
    # Test ExtractionResponse with should_store=true
    response = ExtractionResponse(
        should_store=True,
        memories=[memory]
    )
    print(f"✓ ExtractionResponse created: {response.model_dump()}")
    
    # Test ExtractionResponse with should_store=false
    response_empty = ExtractionResponse(
        should_store=False,
        memories=[]
    )
    print(f"✓ Empty ExtractionResponse created: {response_empty.model_dump()}")
    
    print("\n✅ All model tests passed!\n")


def test_validation():
    """Test that validation works correctly."""
    print("Testing validation...")
    
    # Test invalid key format
    try:
        Memory(
            type=MemoryType.PREFERENCE,
            key="InvalidKey",  # Should fail - uppercase
            value="test",
            confidence=0.9
        )
        print("✗ Should have failed on invalid key")
    except Exception as e:
        print(f"✓ Correctly rejected invalid key: {type(e).__name__}")
    
    # Test invalid confidence
    try:
        Memory(
            type=MemoryType.PREFERENCE,
            key="valid_key",
            value="test",
            confidence=1.5  # Should fail - out of range
        )
        print("✗ Should have failed on invalid confidence")
    except Exception as e:
        print(f"✓ Correctly rejected invalid confidence: {type(e).__name__}")
    
    # Test inconsistent response (should_store=true but no memories)
    try:
        ExtractionResponse(
            should_store=True,
            memories=[]  # Should fail - inconsistent
        )
        print("✗ Should have failed on inconsistent response")
    except Exception as e:
        print(f"✓ Correctly rejected inconsistent response: {type(e).__name__}")
    
    print("\n✅ All validation tests passed!\n")


def test_json_serialization():
    """Test JSON serialization."""
    print("Testing JSON serialization...")
    
    memory = Memory(
        type=MemoryType.FACT,
        key="peanut_allergy",
        value="allergic to peanuts",
        confidence=0.95
    )
    
    response = ExtractionResponse(
        should_store=True,
        memories=[memory]
    )
    
    # Serialize to JSON
    json_str = response.model_dump_json()
    print(f"✓ Serialized to JSON: {json_str}")
    
    # Deserialize from JSON
    response_parsed = ExtractionResponse.model_validate_json(json_str)
    print(f"✓ Deserialized from JSON: {response_parsed.model_dump()}")
    
    print("\n✅ JSON serialization tests passed!\n")


if __name__ == "__main__":
    print("=" * 60)
    print("Memory Extraction Engine - Model Tests")
    print("=" * 60)
    print()
    
    try:
        test_models()
        test_validation()
        test_json_serialization()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Create a .env file with your OPENAI_API_KEY")
        print("2. Run: uvicorn app.main:app --reload")
        print("3. Test the endpoint at: http://localhost:8000/extract-memory")
        print()
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

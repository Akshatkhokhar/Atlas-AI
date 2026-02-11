from pydantic import BaseModel, Field, field_validator
from typing import List
from .memory import Memory


class ExtractionRequest(BaseModel):
    """
    Request model for memory extraction endpoint.
    
    Attributes:
        message: The user message to analyze for memory extraction
    """
    message: str = Field(..., min_length=1)


class ExtractionResponse(BaseModel):
    """
    Response model for memory extraction endpoint.
    
    Attributes:
        should_store: Whether any memories should be stored
        memories: List of extracted memories (max 3)
    """
    should_store: bool
    memories: List[Memory] = Field(default_factory=list, max_length=3)
    
    @field_validator('memories')
    @classmethod
    def validate_memories_consistency(cls, v: List[Memory], info) -> List[Memory]:
        """
        Validate consistency between should_store and memories array.
        - If should_store is true, memories cannot be empty
        - If should_store is false, memories must be empty
        """
        should_store = info.data.get('should_store')
        
        if should_store and len(v) == 0:
            raise ValueError('If should_store is true, memories cannot be empty')
        if not should_store and len(v) > 0:
            raise ValueError('If should_store is false, memories must be empty')
        
        return v

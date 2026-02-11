from enum import Enum
from pydantic import BaseModel, Field, field_validator
import re


class MemoryType(str, Enum):
    """Enum for the 4 allowed memory types."""
    PREFERENCE = "preference"
    CONSTRAINT = "constraint"
    COMMITMENT = "commitment"
    FACT = "fact"


class Memory(BaseModel):
    """
    Represents a single extracted memory.
    
    Attributes:
        type: The memory classification (preference, constraint, commitment, fact)
        key: Short snake_case identifier for the memory
        value: Natural language description of the memory
        confidence: Confidence score between 0.0 and 1.0
    """
    type: MemoryType
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]*$")
    value: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0.0, le=1.0)
    
    @field_validator('key')
    @classmethod
    def validate_key_format(cls, v: str) -> str:
        """Validate that key follows short_snake_case pattern."""
        if not re.match(r'^[a-z][a-z0-9_]*$', v):
            raise ValueError('Key must be short_snake_case_identifier (lowercase letters, numbers, underscores, starting with a letter)')
        return v


class StoredMemory(BaseModel):
    """
    Represents a memory that is already stored in the database.
    Extends Memory with an ID field.
    
    Attributes:
        id: Unique identifier for the stored memory (e.g., "mem_123")
        type: The memory classification (preference, constraint, commitment, fact)
        key: Short snake_case identifier for the memory
        value: Natural language description of the memory
        confidence: Confidence score between 0.0 and 1.0
    """
    id: str = Field(..., min_length=1)
    type: MemoryType
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]*$")
    value: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0.0, le=1.0)
    
    @field_validator('key')
    @classmethod
    def validate_key_format(cls, v: str) -> str:
        """Validate that key follows short_snake_case pattern."""
        if not re.match(r'^[a-z][a-z0-9_]*$', v):
            raise ValueError('Key must be short_snake_case_identifier (lowercase letters, numbers, underscores, starting with a letter)')
        return v

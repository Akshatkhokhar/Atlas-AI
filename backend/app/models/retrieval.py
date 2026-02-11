"""
Data models for Phase 4: Memory Retrieval and Response Conditioning
"""
from pydantic import BaseModel, Field
from typing import List
from .memory import MemoryType


class StoredMemoryForRetrieval(BaseModel):
    """
    Stored memory structure for retrieval input.
    
    Attributes:
        memory_id: Unique identifier for the memory
        type: Memory type (preference, constraint, commitment, fact)
        key: Short snake_case identifier
        value: Natural language description
        confidence: Confidence score (0.0 to 1.0)
        is_active: Whether the memory is currently active
    """
    memory_id: str = Field(..., min_length=1)
    type: MemoryType
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]*$")
    value: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_active: bool


class SelectedMemory(BaseModel):
    """
    A memory selected for response conditioning.
    
    Attributes:
        memory_id: Unique identifier for the memory
        type: Memory type
        key: Short snake_case identifier
        value: Natural language description
    """
    memory_id: str = Field(..., min_length=1)
    type: MemoryType
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]*$")
    value: str = Field(..., min_length=1)


class RetrievalRequest(BaseModel):
    """
    Input to the memory retrieval agent.
    
    Attributes:
        current_message: The current user message
        active_memories: List of active stored memories for the user
    """
    current_message: str = Field(..., min_length=1)
    active_memories: List[StoredMemoryForRetrieval]


class RetrievalResponse(BaseModel):
    """
    Output from the memory retrieval agent.
    
    Attributes:
        selected_memories: List of memories selected for response conditioning (max 5)
    """
    selected_memories: List[SelectedMemory] = Field(..., max_length=5)

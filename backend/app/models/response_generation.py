"""
Data models for Phase 5: Response Generation
"""
from pydantic import BaseModel, Field
from typing import List
from .retrieval import SelectedMemory


class ResponseGenerationRequest(BaseModel):
    """
    Input to the response generation agent.
    
    Attributes:
        current_message: The current user message
        selected_memories: List of relevant memories from Phase 4 (max 5)
        conversation_history: Optional conversation history for context
    """
    current_message: str = Field(..., min_length=1)
    selected_memories: List[SelectedMemory] = Field(default=[], max_length=5)
    conversation_history: List[dict] = Field(default=[])


class ResponseGenerationResponse(BaseModel):
    """
    Output from the response generation agent.
    
    Attributes:
        response: The final user-facing response text
    """
    response: str = Field(..., min_length=1)

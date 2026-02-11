from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from .memory import Memory, StoredMemory


class ActionType(str, Enum):
    """Enum for the 4 allowed action types."""
    INSERT = "insert"
    UPDATE = "update"
    DEACTIVATE = "deactivate"
    DISCARD = "discard"


class Action(BaseModel):
    """
    Represents a single action to be taken on a memory.
    
    Attributes:
        action: The action type (insert, update, deactivate, discard)
        memory: The memory object involved in the action
        target_memory_id: ID of existing memory (for update/deactivate), null otherwise
    """
    action: ActionType
    memory: Memory
    target_memory_id: Optional[str] = None
    
    @field_validator('target_memory_id')
    @classmethod
    def validate_target_id_consistency(cls, v: Optional[str], info) -> Optional[str]:
        """
        Validate consistency between action type and target_memory_id:
        - insert/discard: target_memory_id must be None
        - update/deactivate: target_memory_id must not be None
        """
        action = info.data.get('action')
        
        if action in [ActionType.INSERT, ActionType.DISCARD] and v is not None:
            raise ValueError(f'{action.value} action must have target_memory_id=None')
        
        if action in [ActionType.UPDATE, ActionType.DEACTIVATE] and v is None:
            raise ValueError(f'{action.value} action must have non-null target_memory_id')
        
        return v


class ConflictResolutionRequest(BaseModel):
    """
    Input to the conflict resolution engine.
    
    Attributes:
        new_memories: List of newly extracted memories to process
        existing_memories: List of currently active memories for the user
    """
    new_memories: List[Memory]
    existing_memories: List[StoredMemory]


class ConflictResolutionResponse(BaseModel):
    """
    Output from the conflict resolution engine.
    
    Attributes:
        actions: List of actions to execute (max 3 per request)
    """
    actions: List[Action] = Field(..., max_length=3)


class ContradictionAnalysisResponse(BaseModel):
    """Response from LLM contradiction analysis."""
    has_contradiction: bool
    contradicting_id: Optional[str] = None
    reasoning: str


class RedundancyAnalysisResponse(BaseModel):
    """Response from LLM redundancy analysis."""
    is_redundant: bool
    reasoning: str

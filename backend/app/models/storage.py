"""
Data models for Phase 3: Database Write Operations
"""
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


class DBOperationType(str, Enum):
    """Enum for database operation types."""
    INSERT_MEMORY = "insert_memory"
    UPDATE_MEMORY = "update_memory"
    DEACTIVATE_MEMORY = "deactivate_memory"
    NO_OP = "no_op"


class MemoryData(BaseModel):
    """
    Data structure for memory document in database.
    
    Attributes:
        user_id: User identifier
        type: Memory type (preference, constraint, commitment, fact)
        key: Short snake_case identifier
        value: Natural language description
        confidence: Confidence score (0.0 to 1.0)
        is_active: Whether the memory is currently active
    """
    user_id: str = Field(..., min_length=1)
    type: str = Field(..., pattern=r"^(preference|constraint|commitment|fact)$")
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]*$")
    value: str = Field(..., min_length=1)
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_active: bool


class DBOperation(BaseModel):
    """
    Represents a single database operation.
    
    Attributes:
        operation: The operation type
        memory_id: Existing memory ID (for update/deactivate), null otherwise
        data: Memory data (null for no_op)
    """
    operation: DBOperationType
    memory_id: Optional[str] = None
    data: Optional[MemoryData] = None
    
    @field_validator('data')
    @classmethod
    def validate_data_consistency(cls, v: Optional[MemoryData], info) -> Optional[MemoryData]:
        """
        Validate consistency between operation type and data:
        - no_op: data must be None
        - all others: data must not be None
        """
        operation = info.data.get('operation')
        
        if operation == DBOperationType.NO_OP and v is not None:
            raise ValueError('no_op operation must have data=None')
        
        if operation != DBOperationType.NO_OP and v is None:
            raise ValueError(f'{operation.value} operation must have non-null data')
        
        return v
    
    @field_validator('memory_id')
    @classmethod
    def validate_memory_id_consistency(cls, v: Optional[str], info) -> Optional[str]:
        """
        Validate consistency between operation type and memory_id:
        - insert_memory/no_op: memory_id must be None
        - update_memory/deactivate_memory: memory_id must not be None
        """
        operation = info.data.get('operation')
        
        if operation in [DBOperationType.INSERT_MEMORY, DBOperationType.NO_OP] and v is not None:
            raise ValueError(f'{operation.value} operation must have memory_id=None')
        
        if operation in [DBOperationType.UPDATE_MEMORY, DBOperationType.DEACTIVATE_MEMORY] and v is None:
            raise ValueError(f'{operation.value} operation must have non-null memory_id')
        
        return v


class StorageRequest(BaseModel):
    """
    Input to the database write agent.
    
    Attributes:
        actions: List of actions from Phase 2
        user_id: User identifier
        conversation_id: Optional conversation context identifier
    """
    actions: List[dict] = Field(..., max_length=3)
    user_id: str = Field(..., min_length=1)
    conversation_id: Optional[str] = None


class StorageResponse(BaseModel):
    """
    Output from the database write agent.
    
    Attributes:
        db_operations: List of database operations to execute (max 3)
    """
    db_operations: List[DBOperation] = Field(..., max_length=3)

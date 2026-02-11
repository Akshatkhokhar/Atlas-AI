"""
Phase 3: Database Write Agent Service

Converts approved memory actions from Phase 2 into database operations.
This is NOT a chat assistant - it only outputs structured JSON.
"""
import logging
from typing import List, Optional
from datetime import datetime
from app.models.conflict_resolution import Action, ActionType
from app.models.storage import (
    DBOperation, DBOperationType, MemoryData, StorageResponse
)

logger = logging.getLogger(__name__)


class StorageService:
    """
    Service that converts Phase 2 actions into database operations.
    
    This is a pure transformation service - it does NOT interact with
    the database directly. It only generates the operation specifications.
    """
    
    def __init__(self):
        """Initialize the storage service."""
        pass
    
    def generate_operations(
        self,
        actions: List[Action],
        user_id: str,
        conversation_id: str = None
    ) -> StorageResponse:
        """
        Convert Phase 2 actions into database operations.
        
        Args:
            actions: List of actions from conflict resolution (max 3)
            user_id: User identifier
            conversation_id: Optional conversation context
            
        Returns:
            StorageResponse with list of database operations
        """
        logger.info(f"Generating database operations for user {user_id}: {len(actions)} actions")
        
        db_operations = []
        
        for action in actions[:3]:  # Enforce max 3
            operation = self._convert_action_to_operation(action, user_id)
            if operation:
                db_operations.append(operation)
        
        logger.info(f"Generated {len(db_operations)} database operations")
        
        return StorageResponse(db_operations=db_operations)
    
    def _convert_action_to_operation(
        self,
        action: Action,
        user_id: str
    ) -> Optional[DBOperation]:
        """
        Convert a single action into a database operation.
        
        Args:
            action: Action from Phase 2
            user_id: User identifier
            
        Returns:
            DBOperation or None
        """
        memory = action.memory
        
        # Map action types to database operations
        if action.action == ActionType.INSERT:
            logger.info(f"Converting INSERT action for key: {memory.key}")
            return DBOperation(
                operation=DBOperationType.INSERT_MEMORY,
                memory_id=None,
                data=MemoryData(
                    user_id=user_id,
                    type=memory.type.value,
                    key=memory.key,
                    value=memory.value,
                    confidence=memory.confidence,
                    is_active=True
                )
            )
        
        elif action.action == ActionType.UPDATE:
            logger.info(f"Converting UPDATE action for key: {memory.key}, target: {action.target_memory_id}")
            return DBOperation(
                operation=DBOperationType.UPDATE_MEMORY,
                memory_id=action.target_memory_id,
                data=MemoryData(
                    user_id=user_id,
                    type=memory.type.value,
                    key=memory.key,
                    value=memory.value,
                    confidence=memory.confidence,
                    is_active=True
                )
            )
        
        elif action.action == ActionType.DEACTIVATE:
            logger.info(f"Converting DEACTIVATE action for target: {action.target_memory_id}")
            return DBOperation(
                operation=DBOperationType.DEACTIVATE_MEMORY,
                memory_id=action.target_memory_id,
                data=MemoryData(
                    user_id=user_id,
                    type=memory.type.value,
                    key=memory.key,
                    value=memory.value,
                    confidence=memory.confidence,
                    is_active=False
                )
            )
        
        elif action.action == ActionType.DISCARD:
            logger.info(f"Converting DISCARD action to NO_OP for key: {memory.key}")
            return DBOperation(
                operation=DBOperationType.NO_OP,
                memory_id=None,
                data=None
            )
        
        else:
            logger.warning(f"Unknown action type: {action.action}")
            return None

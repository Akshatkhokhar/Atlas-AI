import logging
from typing import List, Optional
from app.models.memory import Memory, StoredMemory
from app.models.conflict_resolution import (
    Action, ActionType, ConflictResolutionResponse,
    ContradictionAnalysisResponse, RedundancyAnalysisResponse
)
from app.clients.llm_client import LLMClient

logger = logging.getLogger(__name__)


class ConfidenceFilter:
    """
    Filters out memories with low confidence scores.
    """
    
    CONFIDENCE_THRESHOLD = 0.5
    
    def should_discard(self, memory: Memory) -> bool:
        """
        Check if memory should be discarded due to low confidence.
        
        Args:
            memory: The memory to check
            
        Returns:
            True if confidence < 0.5, False otherwise
        """
        return memory.confidence < self.CONFIDENCE_THRESHOLD


class DuplicateDetector:
    """
    Detects exact duplicates based on type and key matching.
    """
    
    def find_duplicate(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> Optional[StoredMemory]:
        """
        Find an existing memory with the same type and key.
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            The matching StoredMemory if found, None otherwise
        """
        for existing in existing_memories:
            if (existing.type == new_memory.type and 
                existing.key == new_memory.key):
                return existing
        return None


class ContradictionDetector:
    """
    Detects semantic contradictions using LLM analysis.
    """
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def find_contradiction(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> Optional[StoredMemory]:
        """
        Find an existing memory that contradicts the new memory.
        
        Uses LLM to perform semantic analysis. Only checks memories
        of the same type (constraints and preferences can contradict
        within their own types).
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            The contradicting StoredMemory if found, None otherwise
        """
        # Only check memories of the same type
        same_type_memories = [
            m for m in existing_memories 
            if m.type == new_memory.type
        ]
        
        if not same_type_memories:
            return None
        
        try:
            # Build prompt for LLM
            system_prompt = self._build_contradiction_prompt(
                new_memory, same_type_memories
            )
            
            # Call LLM
            response = self.llm_client.analyze_contradiction(system_prompt)
            
            # Parse LLM response to find contradicting memory
            if response.has_contradiction and response.contradicting_id:
                return self._find_memory_by_id(
                    response.contradicting_id,
                    same_type_memories
                )
        except Exception as e:
            logger.error(f"Contradiction detection failed: {str(e)}")
            # Conservative approach: return None on error
            return None
        
        return None
    
    def _build_contradiction_prompt(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> str:
        """Build prompt for LLM contradiction detection."""
        memories_list = "\n".join([
            f"- ID: {m.id}, Key: {m.key}, Value: {m.value}"
            for m in existing_memories
        ])
        
        prompt = f"""You are analyzing whether a new memory contradicts existing memories.

New memory:
- Type: {new_memory.type.value}
- Key: {new_memory.key}
- Value: {new_memory.value}

Existing memories of the same type:
{memories_list}

Determine if the new memory contradicts any existing memory. A contradiction means they cannot both be true at the same time.

Be conservative: only mark as contradiction if there is a clear conflict.

Respond with JSON:
{{
  "has_contradiction": true/false,
  "contradicting_id": "mem_id" or null,
  "reasoning": "explanation"
}}"""
        
        return prompt
    
    def _find_memory_by_id(
        self,
        memory_id: str,
        memories: List[StoredMemory]
    ) -> Optional[StoredMemory]:
        """Find a memory by its ID."""
        for memory in memories:
            if memory.id == memory_id:
                return memory
        return None


class RedundancyDetector:
    """
    Detects semantic redundancy using LLM analysis.
    """
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def is_redundant(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> bool:
        """
        Check if new memory is semantically redundant with existing memories.
        
        Uses LLM to perform semantic similarity analysis. A memory is
        redundant if it conveys the same information as an existing memory.
        
        Conservative approach: when uncertain, returns False (prefer to insert).
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            True if redundant, False otherwise
        """
        if not existing_memories:
            return False
        
        try:
            # Build prompt for LLM
            system_prompt = self._build_redundancy_prompt(
                new_memory, existing_memories
            )
            
            # Call LLM
            response = self.llm_client.analyze_redundancy(system_prompt)
            
            return response.is_redundant
        except Exception as e:
            logger.error(f"Redundancy detection failed: {str(e)}")
            # Conservative approach: return False on error (prefer to insert)
            return False
    
    def _build_redundancy_prompt(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> str:
        """Build prompt for LLM redundancy detection."""
        memories_list = "\n".join([
            f"- Type: {m.type.value}, Key: {m.key}, Value: {m.value}"
            for m in existing_memories
        ])
        
        prompt = f"""You are analyzing whether a new memory is redundant with existing memories.

New memory:
- Type: {new_memory.type.value}
- Key: {new_memory.key}
- Value: {new_memory.value}

Existing memories:
{memories_list}

Determine if the new memory conveys the same information as any existing memory. Redundant means the new memory adds no new information.

Be conservative: only mark as redundant if the information is clearly the same.

Respond with JSON:
{{
  "is_redundant": true/false,
  "reasoning": "explanation"
}}"""
        
        return prompt


class ConflictResolutionService:
    """
    Core service that orchestrates the conflict resolution pipeline.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the service with an LLM client for semantic analysis.
        
        Args:
            llm_client: Client for making LLM API calls
        """
        self.llm_client = llm_client
        self.confidence_filter = ConfidenceFilter()
        self.duplicate_detector = DuplicateDetector()
        self.contradiction_detector = ContradictionDetector(llm_client)
        self.redundancy_detector = RedundancyDetector(llm_client)
    
    def resolve_conflicts(
        self,
        new_memories: List[Memory],
        existing_memories: List[StoredMemory]
    ) -> ConflictResolutionResponse:
        """
        Process new memories and determine actions for each.
        
        Args:
            new_memories: List of newly extracted memories
            existing_memories: List of currently active memories
            
        Returns:
            ConflictResolutionResponse with list of actions
        """
        actions = []
        
        for new_memory in new_memories:
            # Stop if we've reached the maximum of 3 actions
            if len(actions) >= 3:
                logger.warning(f"Reached maximum of 3 actions, stopping processing")
                break
            
            # Pipeline: each stage can classify the memory
            action = None
            
            # Stage 1: Confidence filter
            if self.confidence_filter.should_discard(new_memory):
                logger.info(f"Memory discarded due to low confidence: {new_memory.key}")
                action = Action(
                    action=ActionType.DISCARD,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            # Stage 2: Duplicate detection
            elif (duplicate := self.duplicate_detector.find_duplicate(
                new_memory, existing_memories
            )):
                logger.info(f"Duplicate found for {new_memory.key}, updating {duplicate.id}")
                action = Action(
                    action=ActionType.UPDATE,
                    memory=new_memory,
                    target_memory_id=duplicate.id
                )
            
            # Stage 3: Contradiction detection
            elif (contradiction := self.contradiction_detector.find_contradiction(
                new_memory, existing_memories
            )):
                logger.info(f"Contradiction found: {new_memory.key} contradicts {contradiction.id}")
                # Generate two actions: deactivate old, insert new
                # Check if we have room for both actions
                if len(actions) < 2:
                    actions.append(Action(
                        action=ActionType.DEACTIVATE,
                        memory=Memory(
                            type=contradiction.type,
                            key=contradiction.key,
                            value=contradiction.value,
                            confidence=contradiction.confidence
                        ),
                        target_memory_id=contradiction.id
                    ))
                    action = Action(
                        action=ActionType.INSERT,
                        memory=new_memory,
                        target_memory_id=None
                    )
                else:
                    # Not enough room for both actions, just deactivate
                    action = Action(
                        action=ActionType.DEACTIVATE,
                        memory=Memory(
                            type=contradiction.type,
                            key=contradiction.key,
                            value=contradiction.value,
                            confidence=contradiction.confidence
                        ),
                        target_memory_id=contradiction.id
                    )
            
            # Stage 4: Redundancy detection
            elif self.redundancy_detector.is_redundant(
                new_memory, existing_memories
            ):
                logger.info(f"Memory is redundant: {new_memory.key}")
                action = Action(
                    action=ActionType.DISCARD,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            # Stage 5: Default to insert
            else:
                logger.info(f"No conflicts found, inserting: {new_memory.key}")
                action = Action(
                    action=ActionType.INSERT,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            if action:
                actions.append(action)
        
        logger.info(f"Conflict resolution complete: {len(actions)} actions generated")
        return ConflictResolutionResponse(actions=actions[:3])  # Enforce max 3

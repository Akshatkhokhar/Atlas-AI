"""
Phase 4: Memory Retrieval and Response Conditioning Service

Selects the most relevant memories to influence the AI's next response.
This is NOT a chat assistant - it only outputs structured JSON.
"""
import logging
from typing import List
from app.models.retrieval import (
    StoredMemoryForRetrieval, SelectedMemory, RetrievalResponse
)
from app.models.memory import MemoryType
from app.clients.llm_client import LLMClient

logger = logging.getLogger(__name__)


class MemoryRetrievalService:
    """
    Service that selects relevant memories for response conditioning.
    
    Uses LLM to perform semantic relevance analysis between the current
    message and stored memories.
    """
    
    # Priority order for memory types (when equally relevant)
    # Facts get highest priority when they directly answer questions
    TYPE_PRIORITY = {
        MemoryType.FACT: 1,  # Highest priority for direct answers
        MemoryType.CONSTRAINT: 2,
        MemoryType.PREFERENCE: 3,
        MemoryType.COMMITMENT: 4
    }
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the retrieval service.
        
        Args:
            llm_client: Client for making LLM API calls
        """
        self.llm_client = llm_client
    
    def select_memories(
        self,
        current_message: str,
        active_memories: List[StoredMemoryForRetrieval]
    ) -> RetrievalResponse:
        """
        Select the most relevant memories for the current message.
        
        Args:
            current_message: The current user message
            active_memories: List of active stored memories
            
        Returns:
            RetrievalResponse with selected memories (max 5)
        """
        logger.info(f"Selecting memories for message: {current_message[:100]}...")
        logger.info(f"Total active memories: {len(active_memories)}")
        
        # Filter to only active memories
        active_only = [m for m in active_memories if m.is_active]
        logger.info(f"Active memories after filtering: {len(active_only)}")
        
        if not active_only:
            logger.info("No active memories found, returning empty list")
            return RetrievalResponse(selected_memories=[])
        
        # Use LLM to determine relevance
        try:
            relevant_memories = self._get_relevant_memories(
                current_message,
                active_only
            )
            
            # Sort by priority and limit to 5
            sorted_memories = self._sort_by_priority(relevant_memories)
            selected = sorted_memories[:5]
            
            logger.info(f"Selected {len(selected)} memories for response conditioning")
            
            # Convert to SelectedMemory objects
            selected_memory_objects = [
                SelectedMemory(
                    memory_id=m.memory_id,
                    type=m.type,
                    key=m.key,
                    value=m.value
                )
                for m in selected
            ]
            
            return RetrievalResponse(selected_memories=selected_memory_objects)
            
        except Exception as e:
            logger.error(f"Memory retrieval failed: {str(e)}")
            # Conservative approach: return empty on error
            return RetrievalResponse(selected_memories=[])
    
    def _get_relevant_memories(
        self,
        current_message: str,
        memories: List[StoredMemoryForRetrieval]
    ) -> List[StoredMemoryForRetrieval]:
        """
        Use LLM to determine which memories are relevant.
        
        Args:
            current_message: The current user message
            memories: List of memories to evaluate
            
        Returns:
            List of relevant memories
        """
        # Build prompt for LLM
        prompt = self._build_relevance_prompt(current_message, memories)
        
        # Call LLM - analyze_message returns a dict when json_mode=True
        response = self.llm_client.analyze_message(
            system_prompt=prompt,
            user_message="Analyze relevance",
            json_mode=True
        )
        
        # Extract relevant memory IDs from the dict response
        relevant_ids = response.get("relevant_memory_ids", [])
        
        # Filter memories by relevant IDs
        relevant = [m for m in memories if m.memory_id in relevant_ids]
        
        logger.info(f"LLM identified {len(relevant)} relevant memories")
        
        return relevant
    
    def _build_relevance_prompt(
        self,
        current_message: str,
        memories: List[StoredMemoryForRetrieval]
    ) -> str:
        """Build prompt for LLM relevance analysis."""
        memories_list = "\n".join([
            f"- ID: {m.memory_id}, Type: {m.type.value}, Key: {m.key}, Value: {m.value}"
            for m in memories
        ])
        
        prompt = f"""You are a memory retrieval agent.

If the user asks about information that matches a stored memory key, you MUST select that memory.

━━━━━━━━━━━━━━━━━━━━━━DIRECT KEY MATCHING RULES━━━━━━━━━━━━━━━━━━━━━━
Perform semantic matching between the user question and memory keys:

- "my name" / "what is my name" → user_name
- "my age" / "how old am I" → user_age
- "where do I live" / "my location" → user_location
- "what do I do" / "my job" / "my profession" → user_profession
- "when should we call" / "call time" → preferred_time
- "how to contact" / "contact method" → contact_preference

If a direct factual question is asked and a matching memory exists, it MUST be selected.

━━━━━━━━━━━━━━━━━━━━━━CURRENT MESSAGE━━━━━━━━━━━━━━━━━━━━━━
"{current_message}"

━━━━━━━━━━━━━━━━━━━━━━AVAILABLE MEMORIES━━━━━━━━━━━━━━━━━━━━━━
{memories_list}

━━━━━━━━━━━━━━━━━━━━━━SELECTION RULES━━━━━━━━━━━━━━━━━━━━━━
Select memories that are:
✅ Directly answer the user's question (HIGHEST PRIORITY)
✅ Match semantic intent of the question
✅ Provide constraints that must be followed
✅ Contain relevant preferences
✅ Include relevant commitments or facts

DO NOT select memories that are:
❌ Unrelated to the current message
❌ Redundant
❌ Already implicitly satisfied
❌ Outdated or inactive

━━━━━━━━━━━━━━━━━━━━━━PRIORITY ORDER━━━━━━━━━━━━━━━━━━━━━━
When equally relevant:
1. Facts that directly answer the question (HIGHEST)
2. Constraints (rules that must be followed)
3. Preferences (user preferences)
4. Commitments (future obligations)

━━━━━━━━━━━━━━━━━━━━━━CRITICAL EXAMPLES━━━━━━━━━━━━━━━━━━━━━━
User: "What is my name?"
Memory: {{key: "user_name", value: "Akshat"}}
→ MUST SELECT (direct match)

User: "How old am I?"
Memory: {{key: "user_age", value: "20"}}
→ MUST SELECT (direct match)

User: "When should we schedule a call?"
Memory: {{key: "preferred_time", value: "prefers calls after 11 AM"}}
→ MUST SELECT (relevant constraint)

User: "What's the weather?"
Memory: {{key: "user_name", value: "Akshat"}}
→ DO NOT SELECT (not relevant)

━━━━━━━━━━━━━━━━━━━━━━OUTPUT FORMAT━━━━━━━━━━━━━━━━━━━━━━
Return ONLY a JSON object with the IDs of relevant memories:
{{
  "relevant_memory_ids": ["mem_id1", "mem_id2", ...]
}}

Be precise. Maximum 5 memories. Prioritize direct factual matches."""
        
        return prompt
    
    def _sort_by_priority(
        self,
        memories: List[StoredMemoryForRetrieval]
    ) -> List[StoredMemoryForRetrieval]:
        """
        Sort memories by type priority.
        
        Args:
            memories: List of memories to sort
            
        Returns:
            Sorted list of memories
        """
        return sorted(
            memories,
            key=lambda m: (
                self.TYPE_PRIORITY.get(m.type, 999),  # Priority by type
                -m.confidence  # Higher confidence first
            )
        )

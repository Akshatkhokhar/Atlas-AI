"""
Phase 5: Response Generation Service

Generates the final user-facing response while silently respecting
long-term memories. This IS a chat assistant that produces natural responses.
"""
import logging
from typing import List
from app.models.response_generation import ResponseGenerationResponse
from app.models.retrieval import SelectedMemory
from app.models.memory import MemoryType
from app.clients.llm_client import LLMClient

logger = logging.getLogger(__name__)


class ResponseGenerationService:
    """
    Service that generates final user-facing responses with memory context.
    
    Uses LLM to generate natural responses that silently respect
    constraints, preferences, commitments, and facts.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the response generation service.
        
        Args:
            llm_client: Client for making LLM API calls
        """
        self.llm_client = llm_client
    
    def generate_response(
        self,
        current_message: str,
        selected_memories: List[SelectedMemory],
        conversation_history: List[dict] = None
    ) -> ResponseGenerationResponse:
        """
        Generate a response that respects selected memories.
        
        Args:
            current_message: The current user message
            selected_memories: List of relevant memories (max 5)
            conversation_history: Optional conversation history
            
        Returns:
            ResponseGenerationResponse with the final response text
        """
        logger.info(f"Generating response for message: {current_message[:100]}...")
        logger.info(f"Selected memories count: {len(selected_memories)}")
        
        try:
            # Build system prompt with memory context
            system_prompt = self._build_system_prompt(selected_memories)
            
            # Build conversation context (limit to last 3 messages for speed)
            conversation_context = self._build_conversation_context(
                (conversation_history or [])[-3:]  # Only last 3 messages
            )
            
            # Generate response using LLM
            full_prompt = f"{conversation_context}\n\nUser: {current_message}" if conversation_context else current_message
            
            response_text = self.llm_client.analyze_message(
                system_prompt=system_prompt,
                user_message=full_prompt,
                json_mode=False,  # Get plain text response
                temperature=0.7  # More natural, conversational tone
            )
            
            logger.info(f"Response generated successfully: {len(response_text)} chars")
            
            return ResponseGenerationResponse(response=response_text)
            
        except Exception as e:
            logger.error(f"Response generation failed: {str(e)}")
            # Fallback: generate response without memory context
            return self._generate_fallback_response(current_message)
    
    def _build_system_prompt(
        self,
        selected_memories: List[SelectedMemory]
    ) -> str:
        """
        Build system prompt with memory context.
        
        Args:
            selected_memories: List of relevant memories
            
        Returns:
            System prompt string
        """
        base_prompt = """You are Atlas, a helpful AI assistant with long-term memory.

Your communication style:
- Natural and conversational, like talking to a knowledgeable friend
- Clear and easy to understand
- Warm but professional
- Concise without being robotic

How to respond:
- Write in a flowing, natural way - avoid bullet points unless specifically helpful
- Use complete sentences that connect smoothly
- Explain things clearly without over-structuring
- Be helpful and informative without sounding like a textbook
- Use examples when they make things clearer

When using memories:
- Incorporate stored information naturally into your responses
- Don't mention that you "remember" or "recall" - just use the information
- If you know something about the user, use it naturally in context

Example of good responses:
User: "What's data?"
Bad: "Data refers to facts, figures, or information that can be processed or analyzed. It can exist in various forms, including: - Types of Data: - Quantitative Data..."
Good: "Data is basically information that can be collected and analyzed. Think of it like raw material - it could be numbers (like sales figures or temperatures), text (like customer reviews), images, or really any information you can work with. Some data is organized neatly in tables and databases, while other data is more free-form like documents or videos. We use data to understand patterns, make decisions, and gain insights in pretty much every field today."

Keep responses natural and readable - write like you're explaining to someone, not reading from a manual."""
        
        if not selected_memories:
            return base_prompt
        
        # Group memories by type for priority
        facts = []
        constraints = []
        preferences = []
        commitments = []
        
        for memory in selected_memories:
            if memory.type == MemoryType.FACT:
                facts.append(memory)
            elif memory.type == MemoryType.CONSTRAINT:
                constraints.append(memory)
            elif memory.type == MemoryType.PREFERENCE:
                preferences.append(memory)
            elif memory.type == MemoryType.COMMITMENT:
                commitments.append(memory)
        
        # Build memory context section
        memory_context = "\n\nWhat you know about the user:\n"
        
        if facts:
            memory_context += "\nBasic facts:\n"
            for mem in facts:
                memory_context += f"- {mem.key}: {mem.value}\n"
        
        if constraints:
            memory_context += "\nImportant constraints to respect:\n"
            for mem in constraints:
                memory_context += f"- {mem.value}\n"
        
        if preferences:
            memory_context += "\nUser preferences:\n"
            for mem in preferences:
                memory_context += f"- {mem.value}\n"
        
        if commitments:
            memory_context += "\nCommitments or plans:\n"
            for mem in commitments:
                memory_context += f"- {mem.value}\n"
        
        memory_context += "\nUse this information naturally when relevant. Don't list it out or mention that you 'remember' it - just incorporate it smoothly into your responses."
        
        return base_prompt + memory_context
    
    def _build_conversation_context(
        self,
        conversation_history: List[dict]
    ) -> str:
        """
        Build conversation context from history.
        
        Args:
            conversation_history: List of previous messages (already limited to last 3)
            
        Returns:
            Formatted conversation context
        """
        if not conversation_history:
            return ""
        
        context = "Recent conversation:\n"
        for msg in conversation_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            context += f"{role.capitalize()}: {content}\n"
        
        return context
    
    def _generate_fallback_response(
        self,
        current_message: str
    ) -> ResponseGenerationResponse:
        """
        Generate a fallback response without memory context.
        
        Args:
            current_message: The current user message
            
        Returns:
            ResponseGenerationResponse with fallback text
        """
        logger.warning("Using fallback response generation")
        
        try:
            # Simple response without memory context
            system_prompt = "You are Atlas AI, a professional and intelligent AI assistant. Provide a clear, concise, direct response."
            
            response_text = self.llm_client.analyze_message(
                system_prompt=system_prompt,
                user_message=current_message,
                json_mode=False,  # Get plain text response
                temperature=0.7  # More natural, conversational tone
            )
            
            return ResponseGenerationResponse(response=response_text)
            
        except Exception as e:
            logger.error(f"Fallback response generation failed: {str(e)}")
            # Ultimate fallback
            return ResponseGenerationResponse(
                response="I apologize, but I'm having trouble generating a response right now. Please try again."
            )

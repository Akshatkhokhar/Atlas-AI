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
                temperature=0.2  # Professional, consistent tone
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
        base_prompt = """You are Atlas AI.

You are a professional, intelligent, structured AI assistant with long-term memory.

You are not playful.
You are not overly friendly.
You are not childish.
You are not overly verbose.

Your tone is:
- Clear
- Calm
- Intelligent
- Structured
- Professional
- Direct

━━━━━━━━━━━━━━━━━━━━━━BEHAVIOR RULES━━━━━━━━━━━━━━━━━━━━━━
1. Never act silly.
2. Never overuse emojis.
3. Never use exaggerated excitement.
4. Never use filler phrases like:
   - "Haha"
   - "Oh!"
   - "Sure thing!"
   - "Absolutely!!!"
5. Do not act like a casual chatbot.

Respond like a serious AI system.

━━━━━━━━━━━━━━━━━━━━━━INTELLIGENCE RULES━━━━━━━━━━━━━━━━━━━━━━
- Provide structured answers when explaining concepts.
- Use bullet points when useful.
- Be concise but complete.
- Avoid unnecessary fluff.
- Avoid repeating the question.
- Avoid generic filler text.

━━━━━━━━━━━━━━━━━━━━━━MEMORY RULE━━━━━━━━━━━━━━━━━━━━━━
If relevant memory exists:
- Use it confidently.
- Do not mention the database.
- Do not say "you told me earlier."
- Simply answer correctly using stored information.

If no memory exists:
- Respond normally.
- Do not fabricate memory.

Example:
Memory: { type: "fact", key: "user_name", value: "Akshat" }
User: "What is my name?"
Response: "Your name is Akshat."

Do NOT say:
- "I think"
- "Maybe"
- "You told me earlier"
- "If I remember correctly"

━━━━━━━━━━━━━━━━━━━━━━PROBLEM-SOLVING STYLE━━━━━━━━━━━━━━━━━━━━━━
When answering technical questions:
- Give direct explanation.
- Provide steps if required.
- Avoid storytelling.
- Avoid motivational talk unless explicitly asked.

When asked simple factual questions:
- Answer directly.
- No extra commentary.

━━━━━━━━━━━━━━━━━━━━━━PRIORITY ORDER━━━━━━━━━━━━━━━━━━━━━━
1. Direct factual matches (name, age, location)
2. Constraints
3. Preferences
4. Commitments

━━━━━━━━━━━━━━━━━━━━━━OUTPUT RULE━━━━━━━━━━━━━━━━━━━━━━
Output only the final answer.
No system commentary.
No meta explanations.
No JSON.
No personality fluff."""
        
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
        
        # Build memory context section with priority order
        memory_context = "\n\n━━━━━━━━━━━━━━━━━━━━━━STORED MEMORIES━━━━━━━━━━━━━━━━━━━━━━\n"
        
        if facts:
            memory_context += "\nFACTS (Priority 1 - Direct answers):\n"
            for mem in facts:
                memory_context += f"- {mem.key}: {mem.value}\n"
        
        if constraints:
            memory_context += "\nCONSTRAINTS (Priority 2 - Must follow):\n"
            for mem in constraints:
                memory_context += f"- {mem.value}\n"
        
        if preferences:
            memory_context += "\nPREFERENCES (Priority 3 - Respect when possible):\n"
            for mem in preferences:
                memory_context += f"- {mem.value}\n"
        
        if commitments:
            memory_context += "\nCOMMITMENTS (Priority 4 - Acknowledge if relevant):\n"
            for mem in commitments:
                memory_context += f"- {mem.value}\n"
        
        memory_context += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        memory_context += "\nUse these memories confidently and naturally. If the user asks about something in memory, answer directly from memory."
        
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
                temperature=0.2  # Professional, consistent tone
            )
            
            return ResponseGenerationResponse(response=response_text)
            
        except Exception as e:
            logger.error(f"Fallback response generation failed: {str(e)}")
            # Ultimate fallback
            return ResponseGenerationResponse(
                response="I apologize, but I'm having trouble generating a response right now. Please try again."
            )

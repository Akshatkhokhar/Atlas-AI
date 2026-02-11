"""
Mock response service for demo purposes when OpenAI API is not available
"""
import random
from typing import List
from app.models.response_generation import ResponseGenerationResponse
from app.models.retrieval import SelectedMemory


class MockResponseService:
    """Generates mock responses without calling OpenAI API"""
    
    def __init__(self):
        self.responses = [
            "I'd be happy to help you with that!",
            "That's a great question. Let me think about that.",
            "I understand. How can I assist you further?",
            "Thanks for sharing that with me.",
            "I'm here to help. What would you like to know?",
            "That sounds interesting. Tell me more.",
            "I appreciate you letting me know.",
            "Let me help you with that.",
            "I'm listening. Please continue.",
            "That makes sense. What else can I help with?"
        ]
    
    def generate_response(
        self,
        current_message: str,
        selected_memories: List[SelectedMemory],
        conversation_history: List[dict]
    ) -> ResponseGenerationResponse:
        """Generate a mock response"""
        
        # Simple logic based on message content
        message_lower = current_message.lower()
        
        if any(word in message_lower for word in ['hello', 'hi', 'hey']):
            response = "Hello! I'm your AI assistant with long-term memory. How can I help you today?"
        elif any(word in message_lower for word in ['bye', 'goodbye', 'see you']):
            response = "Goodbye! Feel free to come back anytime."
        elif any(word in message_lower for word in ['thank', 'thanks']):
            response = "You're welcome! Is there anything else I can help you with?"
        elif '?' in current_message:
            response = "That's a great question! " + random.choice(self.responses)
        else:
            response = random.choice(self.responses)
        
        # Add memory context if available
        if selected_memories:
            memory_note = f" (I'm keeping in mind your {len(selected_memories)} preference(s))"
            response += memory_note
        
        return ResponseGenerationResponse(response=response)

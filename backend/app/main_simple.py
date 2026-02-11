"""
Simplified backend for demo purposes - works without OpenAI API key
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import random

app = FastAPI()

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class SelectedMemory(BaseModel):
    memory_id: str
    type: str
    key: str
    value: str

class ResponseRequest(BaseModel):
    current_message: str
    selected_memories: List[SelectedMemory] = []
    conversation_history: List[dict] = []

class ResponseResponse(BaseModel):
    response: str

class MemoryResponse(BaseModel):
    memories: List[dict] = []

# Simple response templates
RESPONSES = {
    "greeting": [
        "Hello! How can I help you today?",
        "Hi there! What can I do for you?",
        "Hey! I'm here to assist you.",
    ],
    "farewell": [
        "Goodbye! Have a great day!",
        "See you later!",
        "Take care!",
    ],
    "thanks": [
        "You're welcome!",
        "Happy to help!",
        "Anytime!",
    ],
    "default": [
        "That's interesting! Tell me more.",
        "I understand. How can I help with that?",
        "Got it! What would you like to do next?",
        "I'm here to help. What do you need?",
    ]
}

@app.get("/health")
def health():
    return {"status": "healthy", "mode": "simple"}

@app.get("/memory/active")
def get_memories():
    """Return mock memories for demo"""
    return MemoryResponse(memories=[
        {
            "id": "mem_1",
            "type": "preference",
            "key": "call_time",
            "value": "prefers calls after 11 AM",
            "confidence": 0.9,
            "origin_turn": 1,
            "last_used_turn": 3,
            "is_active": True
        },
        {
            "id": "mem_2",
            "type": "constraint",
            "key": "weekend_work",
            "value": "never works on weekends",
            "confidence": 0.95,
            "origin_turn": 2,
            "last_used_turn": 5,
            "is_active": True
        }
    ])

@app.post("/generate-response")
def generate_response(request: ResponseRequest):
    """Generate a simple response"""
    message = request.current_message.lower()
    
    # Determine response type
    if any(word in message for word in ['hello', 'hi', 'hey']):
        response = random.choice(RESPONSES["greeting"])
    elif any(word in message for word in ['bye', 'goodbye', 'see you']):
        response = random.choice(RESPONSES["farewell"])
    elif any(word in message for word in ['thank', 'thanks']):
        response = random.choice(RESPONSES["thanks"])
    else:
        response = random.choice(RESPONSES["default"])
    
    # Add memory context if available
    if request.selected_memories:
        response += f" (I'm keeping your {len(request.selected_memories)} preference(s) in mind)"
    
    return ResponseResponse(response=response)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

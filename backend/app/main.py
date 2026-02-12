# app/main.py
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError, BaseModel
from app.db.mongo import users_col
from app.models.extraction import ExtractionRequest, ExtractionResponse
from app.models.conflict_resolution import ConflictResolutionRequest, ConflictResolutionResponse, Action
from app.models.storage import StorageRequest, StorageResponse
from app.models.retrieval import RetrievalRequest, RetrievalResponse
from app.models.response_generation import ResponseGenerationRequest, ResponseGenerationResponse
from app.models.user import UserCreate, UserLogin, TokenResponse, UserResponse
from app.clients.llm_client import LLMClient, LLMAPIError
from app.services.memory_extraction import MemoryExtractionService
from app.services.conflict_resolution import ConflictResolutionService
from app.services.storage import StorageService
from app.services.retrieval import MemoryRetrievalService
from app.services.response_generation import ResponseGenerationService
from app.services.mock_response import MockResponseService
from app.services.auth import AuthService
from app.middleware.auth import get_current_user
from app.middleware.optional_auth import get_current_user_optional
from app.config import config
from app.utils.logger import setup_logger

# Set up logging
logger = setup_logger("main")

app = FastAPI()

# Add CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

# Initialize services (will be set on startup)
llm_client = None
memory_service = None
conflict_resolution_service = None
storage_service = None
retrieval_service = None
response_generation_service = None
use_mock_mode = False  # Flag to use mock responses


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup and validate configuration."""
    global llm_client, memory_service, conflict_resolution_service, storage_service, retrieval_service, response_generation_service, use_mock_mode
    
    logger.info("Starting Atlas AI...")
    
    # Validate configuration
    try:
        config.validate()
        logger.info("Configuration validated successfully")
        
        # Initialize services
        llm_client = LLMClient(api_key=config.OPENROUTER_API_KEY, model=config.OPENROUTER_MODEL)
        memory_service = MemoryExtractionService(llm_client=llm_client)
        conflict_resolution_service = ConflictResolutionService(llm_client=llm_client)
        storage_service = StorageService()
        retrieval_service = MemoryRetrievalService(llm_client=llm_client)
        response_generation_service = ResponseGenerationService(llm_client=llm_client)
        use_mock_mode = False
        logger.info(f"Services initialized with model: {config.OPENROUTER_MODEL}")
        
    except ValueError as e:
        logger.warning(f"Configuration error: {str(e)}")
        logger.warning("Starting in MOCK MODE - responses will be simulated")
        
        # Initialize mock service
        response_generation_service = MockResponseService()
        use_mock_mode = True
        logger.info("Mock response service initialized")



@app.get("/health")
def health_check():
    """Health check endpoint that verifies database connectivity."""
    try:
        users_col.find_one()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(e)}")


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    """
    Register a new user.
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "securepassword",
            "full_name": "John Doe"
        }
    
    Response:
        {
            "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "token_type": "bearer",
            "user": {
                "id": "user_123",
                "email": "user@example.com",
                "full_name": "John Doe",
                "created_at": "2024-01-01T12:00:00"
            }
        }
    """
    try:
        # Register user
        user = AuthService.register_user(user_data)
        
        # Create access token
        access_token = AuthService.create_access_token(user.id, user.email)
        
        logger.info(f"User registered successfully: {user.email}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except ValueError as e:
        logger.warning(f"Registration failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Registration error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Registration failed")


@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """
    Login with email and password.
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "securepassword"
        }
    
    Response:
        {
            "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "token_type": "bearer",
            "user": {
                "id": "user_123",
                "email": "user@example.com",
                "full_name": "John Doe",
                "created_at": "2024-01-01T12:00:00"
            }
        }
    """
    try:
        # Authenticate user
        user = AuthService.authenticate_user(credentials.email, credentials.password)
        
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # Create access token
        access_token = AuthService.create_access_token(user.id, user.email)
        
        logger.info(f"User logged in successfully: {user.email}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Login failed")


@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(user: UserResponse = Depends(get_current_user)):
    """
    Get current authenticated user information.
    
    Requires: Bearer token in Authorization header
    
    Response:
        {
            "id": "user_123",
            "email": "user@example.com",
            "full_name": "John Doe",
            "created_at": "2024-01-01T12:00:00"
        }
    """
    return user


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None


@app.put("/auth/profile", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    user: UserResponse = Depends(get_current_user)
):
    """
    Update user profile information.
    
    Request Body:
        {
            "full_name": "New Name",
            "current_password": "oldpass",  // Required if changing password
            "new_password": "newpass"
        }
    
    Response:
        {
            "id": "user_123",
            "email": "user@example.com",
            "full_name": "New Name",
            "created_at": "2024-01-01T12:00:00"
        }
    """
    try:
        from app.db.mongo import users_col
        from datetime import datetime
        
        update_data = {}
        
        # Update full name if provided
        if request.full_name is not None:
            update_data["full_name"] = request.full_name
        
        # Update password if provided
        if request.new_password:
            if not request.current_password:
                raise HTTPException(
                    status_code=400,
                    detail="Current password is required to change password"
                )
            
            # Verify current password
            user_doc = users_col.find_one({"_id": user.id})
            if not user_doc:
                raise HTTPException(status_code=404, detail="User not found")
            
            if not AuthService.verify_password(request.current_password, user_doc["password_hash"]):
                raise HTTPException(
                    status_code=400,
                    detail="Current password is incorrect"
                )
            
            # Hash new password
            update_data["password_hash"] = AuthService.hash_password(request.new_password)
        
        # Update user in database
        if update_data:
            update_data["updated_at"] = datetime.utcnow()
            users_col.update_one(
                {"_id": user.id},
                {"$set": update_data}
            )
        
        # Get updated user
        updated_user = AuthService.get_user_by_id(user.id)
        
        logger.info(f"Profile updated for user: {user.email}")
        
        return updated_user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to update profile")


@app.get("/health/llm")
async def llm_health_check():
    """Health check endpoint that verifies LLM connectivity."""
    if llm_client is None:
        logger.error("LLM health check failed: client not initialized")
        raise HTTPException(status_code=503, detail="LLM client not initialized")
    
    try:
        # Simple test call
        test_response = llm_client.analyze_message(
            "You are a test assistant. Respond with valid JSON.",
            "Test message"
        )
        logger.info("LLM health check passed")
        return {"status": "healthy", "llm": "connected"}
    except Exception as e:
        logger.error(f"LLM health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail=f"LLM connection failed: {str(e)}")


@app.post("/extract-memory", response_model=ExtractionResponse)
async def extract_memory(request: ExtractionRequest):
    """
    Analyzes a user message and extracts long-term memories.
    
    Request Body:
        {
            "message": "I prefer calls after 11 AM"
        }
    
    Response:
        {
            "should_store": true,
            "memories": [
                {
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9
                }
            ]
        }
    """
    try:
        logger.info(f"Received extraction request: {request.message[:100]}...")
        
        if memory_service is None:
            logger.error("Memory service not initialized")
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        result = memory_service.extract_memories(request.message)
        
        logger.info(f"Extraction successful: should_store={result.should_store}, "
                   f"memories_count={len(result.memories)}")
        
        return result
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}, input: {request.message[:100]}")
        raise HTTPException(status_code=422, detail=str(e))
    except LLMAPIError as e:
        logger.error(f"LLM API error: {str(e)}, input: {request.message[:100]}")
        raise HTTPException(status_code=503, detail="LLM service unavailable")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}, input: {request.message[:100]}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/resolve-conflicts", response_model=ConflictResolutionResponse)
async def resolve_conflicts(request: ConflictResolutionRequest):
    """
    Processes new memories and determines actions (insert, update, deactivate, discard).
    
    Request Body:
        {
            "new_memories": [
                {
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 2 PM",
                    "confidence": 0.95
                }
            ],
            "existing_memories": [
                {
                    "id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9
                }
            ]
        }
    
    Response:
        {
            "actions": [
                {
                    "action": "update",
                    "memory": {
                        "type": "preference",
                        "key": "call_time",
                        "value": "after 2 PM",
                        "confidence": 0.95
                    },
                    "target_memory_id": "mem_123"
                }
            ]
        }
    """
    try:
        logger.info(f"Received conflict resolution request: {len(request.new_memories)} new memories, "
                   f"{len(request.existing_memories)} existing memories")
        
        if conflict_resolution_service is None:
            logger.error("Conflict resolution service not initialized")
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        result = conflict_resolution_service.resolve_conflicts(
            request.new_memories,
            request.existing_memories
        )
        
        logger.info(f"Conflict resolution successful: {len(result.actions)} actions generated")
        
        return result
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except LLMAPIError as e:
        logger.error(f"LLM API error: {str(e)}")
        raise HTTPException(status_code=503, detail="LLM service unavailable")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")



@app.post("/generate-storage-operations", response_model=StorageResponse)
async def generate_storage_operations(request: StorageRequest):
    """
    Phase 3: Converts approved memory actions into database operations.
    
    This endpoint acts as a backend database write agent. It receives
    actions from Phase 2 and outputs structured JSON describing the
    exact database operations to perform.
    
    Request Body:
        {
            "actions": [
                {
                    "action": "insert",
                    "memory": {
                        "type": "preference",
                        "key": "call_time",
                        "value": "after 11 AM",
                        "confidence": 0.9
                    },
                    "target_memory_id": null
                }
            ],
            "user_id": "user_123",
            "conversation_id": "conv_456"
        }
    
    Response:
        {
            "db_operations": [
                {
                    "operation": "insert_memory",
                    "memory_id": null,
                    "data": {
                        "user_id": "user_123",
                        "type": "preference",
                        "key": "call_time",
                        "value": "after 11 AM",
                        "confidence": 0.9,
                        "is_active": true
                    }
                }
            ]
        }
    """
    try:
        logger.info(f"Received storage request for user {request.user_id}: "
                   f"{len(request.actions)} actions")
        
        if storage_service is None:
            logger.error("Storage service not initialized")
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Parse actions from dict to Action objects
        actions = []
        for action_dict in request.actions:
            try:
                action = Action(**action_dict)
                actions.append(action)
            except Exception as e:
                logger.error(f"Failed to parse action: {str(e)}")
                raise HTTPException(
                    status_code=422,
                    detail=f"Invalid action format: {str(e)}"
                )
        
        # Generate database operations
        result = storage_service.generate_operations(
            actions=actions,
            user_id=request.user_id,
            conversation_id=request.conversation_id
        )
        
        logger.info(f"Storage operations generated: {len(result.db_operations)} operations")
        
        return result
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")



@app.post("/retrieve-memories", response_model=RetrievalResponse)
async def retrieve_memories(request: RetrievalRequest):
    """
    Phase 4: Selects the most relevant memories for response conditioning.
    
    This endpoint acts as a backend memory retrieval agent. It receives
    the current user message and active memories, then outputs structured
    JSON with the selected memories that should influence the response.
    
    Request Body:
        {
            "current_message": "Can we schedule a call?",
            "active_memories": [
                {
                    "memory_id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9,
                    "is_active": true
                }
            ]
        }
    
    Response:
        {
            "selected_memories": [
                {
                    "memory_id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM"
                }
            ]
        }
    """
    try:
        logger.info(f"Received retrieval request: {request.current_message[:100]}...")
        logger.info(f"Active memories count: {len(request.active_memories)}")
        
        if retrieval_service is None:
            logger.error("Retrieval service not initialized")
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Select relevant memories
        result = retrieval_service.select_memories(
            current_message=request.current_message,
            active_memories=request.active_memories
        )
        
        logger.info(f"Memory retrieval complete: {len(result.selected_memories)} memories selected")
        
        return result
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except LLMAPIError as e:
        logger.error(f"LLM API error: {str(e)}")
        raise HTTPException(status_code=503, detail="LLM service unavailable")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")



@app.post("/generate-response", response_model=ResponseGenerationResponse)
async def generate_response(request: ResponseGenerationRequest):
    """
    Phase 5: Generates the final user-facing response with memory context.
    
    This endpoint acts as the final response generation agent. It receives
    the current user message and selected memories, then generates a natural
    response that silently respects the user's constraints and preferences.
    
    Request Body:
        {
            "current_message": "Can we schedule a call for tomorrow?",
            "selected_memories": [
                {
                    "memory_id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM"
                }
            ],
            "conversation_history": [
                {
                    "role": "user",
                    "content": "Hello"
                },
                {
                    "role": "assistant",
                    "content": "Hi! How can I help you?"
                }
            ]
        }
    
    Response:
        {
            "response": "Sure! I can help you schedule a call for tomorrow. What time works best for you? I'm available in the afternoon."
        }
    """
    try:
        logger.info(f"Received response generation request: {request.current_message[:100]}...")
        logger.info(f"Selected memories count: {len(request.selected_memories)}")
        
        if response_generation_service is None:
            logger.error("Response generation service not initialized")
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Generate response with memory context
        result = response_generation_service.generate_response(
            current_message=request.current_message,
            selected_memories=request.selected_memories,
            conversation_history=request.conversation_history
        )
        
        logger.info(f"Response generation complete: {len(result.response)} chars")
        
        return result
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=422, detail=str(e))
    except LLMAPIError as e:
        logger.error(f"LLM API error: {str(e)}")
        raise HTTPException(status_code=503, detail=f"LLM service error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/memory/active")
async def get_active_memories(user: Optional[UserResponse] = Depends(get_current_user_optional)):
    """
    Get all active memories for the user (authenticated or demo_user).
    
    Response:
        {
            "memories": [
                {
                    "id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9,
                    "origin_turn": 1,
                    "last_used_turn": 5,
                    "is_active": true
                }
            ]
        }
    """
    try:
        user_id = user.id if user else "demo_user"
        logger.info(f"Received request for active memories (user_id: {user_id})")
        
        # Query MongoDB for active memories
        from app.db.mongo import memories_col
        
        memories = list(memories_col.find({
            "user_id": user_id,
            "is_active": True
        }))
        
        # Convert MongoDB documents to response format
        memory_list = []
        for mem in memories:
            memory_list.append({
                "id": str(mem.get("_id", "")),
                "type": mem.get("type", ""),
                "key": mem.get("key", ""),
                "value": mem.get("value", ""),
                "confidence": mem.get("confidence", 0.0),
                "origin_turn": mem.get("origin_turn", 0),
                "last_used_turn": mem.get("last_used_turn", 0),
                "is_active": mem.get("is_active", True)
            })
        
        logger.info(f"Returning {len(memory_list)} active memories")
        
        return {
            "memories": memory_list
        }
        
    except Exception as e:
        logger.error(f"Error fetching memories: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch memories: {str(e)}")


class ChatRequest(BaseModel):
    message: str
    conversation_history: List[dict] = []


@app.post("/chat")
async def chat(request: ChatRequest, user: Optional[UserResponse] = Depends(get_current_user_optional)):
    """
    Complete chat endpoint that runs all 5 phases (optimized for speed).
    Supports both authenticated and anonymous users.
    
    1. Extract memories from message (parallel with retrieval)
    2. Resolve conflicts with existing memories (only if needed)
    3. Store new/updated memories (only if needed)
    4. Retrieve relevant memories (parallel with extraction)
    5. Generate response with memory context
    
    Request Body:
        {
            "message": "My name is Akshat",
            "conversation_history": []
        }
    
    Response:
        {
            "response": "Nice to meet you, Akshat!",
            "memories_extracted": 1,
            "memories_used": 0
        }
    """
    try:
        from app.db.mongo import memories_col, conversations_col, turns_col
        import uuid
        from datetime import datetime
        import asyncio
        
        message = request.message
        user_id = user.id if user else "demo_user"  # Use authenticated user or demo_user
        conversation_history = request.conversation_history
        
        logger.info(f"Chat request from user {user_id}: {message[:100]}...")
        
        if conversation_history is None:
            conversation_history = []
        
        # Get or create conversation
        conversation = conversations_col.find_one({"user_id": user_id})
        if not conversation:
            conversation_id = str(uuid.uuid4())
            conversations_col.insert_one({
                "_id": conversation_id,
                "user_id": user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
            logger.info(f"Created new conversation: {conversation_id}")
        else:
            conversation_id = str(conversation["_id"])
            conversations_col.update_one(
                {"_id": conversation_id},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
        
        # Store user turn in database
        user_turn_id = str(uuid.uuid4())
        turns_col.insert_one({
            "_id": user_turn_id,
            "conversation_id": conversation_id,
            "role": "user",
            "content": message,
            "timestamp": datetime.utcnow()
        })
        logger.info(f"Stored user turn: {user_turn_id}")
        
        # Fetch active memories once (used by both extraction and retrieval)
        active_memories = list(memories_col.find({
            "user_id": user_id,
            "is_active": True
        }))
        
        # Convert to format expected by retrieval
        from app.models.retrieval import StoredMemoryForRetrieval
        from app.models.memory import MemoryType
        
        stored_memories = []
        for mem in active_memories:
            stored_memories.append(StoredMemoryForRetrieval(
                memory_id=str(mem.get("_id", "")),
                type=MemoryType(mem.get("type", "fact")),
                key=mem.get("key", ""),
                value=mem.get("value", ""),
                confidence=mem.get("confidence", 0.0),
                is_active=mem.get("is_active", True)
            ))
        
        # OPTIMIZATION: Run extraction and retrieval in parallel
        logger.info("Running extraction and retrieval in parallel...")
        
        async def run_extraction():
            return memory_service.extract_memories(message)
        
        async def run_retrieval():
            return retrieval_service.select_memories(
                current_message=message,
                active_memories=stored_memories
            )
        
        # Execute both in parallel
        extraction_result, retrieval_result = await asyncio.gather(
            run_extraction(),
            run_retrieval()
        )
        
        logger.info(f"Extraction: should_store={extraction_result.should_store}, count={len(extraction_result.memories)}")
        logger.info(f"Retrieved {len(retrieval_result.selected_memories)} relevant memories")
        
        memories_extracted = 0
        
        # PHASE 2-3: Only run conflict resolution and storage if needed
        if extraction_result.should_store and len(extraction_result.memories) > 0:
            logger.info("Processing memory storage...")
            
            # Convert to format expected by conflict resolution
            existing_memory_objects = []
            for mem in active_memories:
                from app.models.memory import StoredMemory
                existing_memory_objects.append(StoredMemory(
                    id=str(mem.get("_id", "")),
                    type=MemoryType(mem.get("type", "fact")),
                    key=mem.get("key", ""),
                    value=mem.get("value", ""),
                    confidence=mem.get("confidence", 0.0)
                ))
            
            # Resolve conflicts
            conflict_result = conflict_resolution_service.resolve_conflicts(
                extraction_result.memories,
                existing_memory_objects
            )
            logger.info(f"Conflict resolution: {len(conflict_result.actions)} actions")
            
            # Execute storage operations
            for action in conflict_result.actions:
                if action.action == "insert":
                    memory_doc = {
                        "_id": str(uuid.uuid4()),
                        "user_id": user_id,
                        "type": action.memory.type.value,
                        "key": action.memory.key,
                        "value": action.memory.value,
                        "confidence": action.memory.confidence,
                        "is_active": True,
                        "origin_turn": len(conversation_history) + 1,
                        "last_used_turn": len(conversation_history) + 1,
                        "created_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                    memories_col.insert_one(memory_doc)
                    memories_extracted += 1
                    logger.info(f"Inserted memory: {action.memory.key} = {action.memory.value}")
                
                elif action.action == "update":
                    memories_col.update_one(
                        {"_id": action.target_memory_id, "user_id": user_id},
                        {
                            "$set": {
                                "value": action.memory.value,
                                "confidence": action.memory.confidence,
                                "updated_at": datetime.utcnow()
                            }
                        }
                    )
                    memories_extracted += 1
                    logger.info(f"Updated memory: {action.target_memory_id}")
                
                elif action.action == "deactivate":
                    memories_col.update_one(
                        {"_id": action.target_memory_id, "user_id": user_id},
                        {
                            "$set": {
                                "is_active": False,
                                "updated_at": datetime.utcnow()
                            }
                        }
                    )
                    logger.info(f"Deactivated memory: {action.target_memory_id}")
        
        # PHASE 5: Generate response
        logger.info("Generating response...")
        response_result = response_generation_service.generate_response(
            current_message=message,
            selected_memories=retrieval_result.selected_memories,
            conversation_history=conversation_history
        )
        
        # Store assistant turn in database
        assistant_turn_id = str(uuid.uuid4())
        turns_col.insert_one({
            "_id": assistant_turn_id,
            "conversation_id": conversation_id,
            "role": "assistant",
            "content": response_result.response,
            "timestamp": datetime.utcnow(),
            "memories_used": [mem.memory_id for mem in retrieval_result.selected_memories],
            "memories_extracted": memories_extracted
        })
        logger.info(f"Stored assistant turn: {assistant_turn_id}")
        
        logger.info(f"Chat complete: response={len(response_result.response)} chars, extracted={memories_extracted}, used={len(retrieval_result.selected_memories)}")
        
        # Extract memory IDs from selected memories
        memory_ids_used = [mem.memory_id for mem in retrieval_result.selected_memories]
        
        return {
            "response": response_result.response,
            "memories_extracted": memories_extracted,
            "memories_used": memory_ids_used,
            "conversation_id": conversation_id
        }
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.get("/memory/active_old")
async def get_active_memories_old():
    """
    Get all active memories for the current user.
    
    Response:
        {
            "memories": [
                {
                    "id": "mem_123",
                    "type": "preference",
                    "key": "call_time",
                    "value": "after 11 AM",
                    "confidence": 0.9,
                    "origin_turn": 1,
                    "last_used_turn": 5,
                    "is_active": true
                }
            ]
        }
    """
    try:
        # For now, return empty memories
        # In production, this would query the database
        logger.info("Received request for active memories")
        
        return {
            "memories": []
        }
        
    except Exception as e:
        logger.error(f"Error fetching memories: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch memories: {str(e)}")


@app.get("/conversation/history")
async def get_conversation_history(user: Optional[UserResponse] = Depends(get_current_user_optional)):
    """
    Get conversation history for user (authenticated or demo_user) from the database.
    
    Response:
        {
            "conversation_id": "conv_123",
            "turns": [
                {
                    "id": "turn_1",
                    "role": "user",
                    "content": "Hello",
                    "timestamp": "2024-01-01T12:00:00"
                },
                {
                    "id": "turn_2",
                    "role": "assistant",
                    "content": "Hi! How can I help?",
                    "timestamp": "2024-01-01T12:00:01"
                }
            ]
        }
    """
    try:
        from app.db.mongo import conversations_col, turns_col
        
        user_id = user.id if user else "demo_user"
        logger.info(f"Fetching conversation history for user: {user_id}")
        
        # Get conversation
        conversation = conversations_col.find_one({"user_id": user_id})
        
        if not conversation:
            logger.info(f"No conversation found for user: {user_id}")
            return {
                "conversation_id": None,
                "turns": []
            }
        
        conversation_id = str(conversation["_id"])
        
        # Get all turns for this conversation, sorted by timestamp
        turns = list(turns_col.find(
            {"conversation_id": conversation_id}
        ).sort("timestamp", 1))
        
        # Convert to response format
        turn_list = []
        for turn in turns:
            turn_list.append({
                "id": str(turn["_id"]),
                "role": turn["role"],
                "content": turn["content"],
                "timestamp": turn["timestamp"].isoformat() if turn.get("timestamp") else None,
                "memories_used": turn.get("memories_used", []),
                "memories_extracted": turn.get("memories_extracted", 0)
            })
        
        logger.info(f"Returning {len(turn_list)} turns for conversation {conversation_id}")
        
        return {
            "conversation_id": conversation_id,
            "turns": turn_list
        }
        
    except Exception as e:
        logger.error(f"Error fetching conversation history: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch conversation history: {str(e)}")

@app.delete("/conversation/delete")
async def delete_conversation(user: Optional[UserResponse] = Depends(get_current_user_optional)):
    """
    Delete all conversation history for user (authenticated or demo_user).
    
    Response:
        {
            "success": true,
            "message": "Conversation deleted"
        }
    """
    try:
        from app.db.mongo import conversations_col, turns_col
        
        user_id = user.id if user else "demo_user"
        logger.info(f"Deleting conversation for user: {user_id}")
        
        # Get conversation
        conversation = conversations_col.find_one({"user_id": user_id})
        
        if conversation:
            conversation_id = str(conversation["_id"])
            
            # Delete all turns
            turns_result = turns_col.delete_many({"conversation_id": conversation_id})
            logger.info(f"Deleted {turns_result.deleted_count} turns")
            
            # Delete conversation
            conversations_col.delete_one({"_id": conversation_id})
            logger.info(f"Deleted conversation: {conversation_id}")
            
            return {
                "success": True,
                "message": f"Deleted conversation with {turns_result.deleted_count} messages"
            }
        else:
            logger.info(f"No conversation found for user: {user.id}")
            return {
                "success": True,
                "message": "No conversation to delete"
            }
        
    except Exception as e:
        logger.error(f"Error deleting conversation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to delete conversation: {str(e)}")

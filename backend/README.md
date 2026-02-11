# Atlas AI Backend

A backend service for Atlas AI - an intelligent assistant that analyzes user messages to identify and extract long-term memories. The system provides a complete memory pipeline from extraction to response generation.

## System Architecture

This is a complete long-form memory system with five phases:

### Phase 1: Memory Extraction
Analyzes user messages and extracts long-term memories with confidence scores.

### Phase 2: Conflict Resolution
Processes extracted memories and determines actions (insert, update, deactivate, discard) by comparing against existing memories.

### Phase 3: Database Write Agent
Converts approved memory actions into structured database operations ready for execution.

### Phase 4: Memory Retrieval
Selects the most relevant memories to influence the AI's response based on the current message.

### Phase 5: Response Generation
Generates natural, user-facing responses that silently respect long-term memories.

## Features

- **4 Memory Types**: preference, constraint, commitment, fact
- **Confidence Scoring**: Each memory includes a confidence score (0-1)
- **Conservative Approach**: When uncertain, defaults to not storing
- **Structured JSON Output**: Always returns valid JSON
- **LLM-Powered**: Uses OpenAI GPT-4 for semantic understanding
- **Type-Safe**: Pydantic models for validation
- **Error Handling**: Retry logic with exponential backoff
- **Comprehensive Logging**: Structured logging throughout

## Architecture

```
┌─────────────────────────────────────────┐
│         FastAPI Endpoint Layer          │
│  - POST /extract-memory (Phase 1)       │
│  - POST /resolve-conflicts (Phase 2)    │
│  - POST /generate-storage-operations    │
│    (Phase 3)                            │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│      Memory Extraction Service          │
│  - Message validation                   │
│  - LLM prompt construction              │
│  - Response parsing & validation        │
│  - Confidence filtering                 │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│    Conflict Resolution Service          │
│  - Confidence filter                    │
│  - Duplicate detection                  │
│  - Contradiction detection (LLM)        │
│  - Redundancy detection (LLM)           │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Storage Service                 │
│  - Action to operation mapping          │
│  - Database operation generation        │
│  - JSON output formatting               │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│          LLM Client Layer               │
│  (OpenAI API with retry logic)          │
└─────────────────────────────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
MONGO_URI=mongodb://localhost:27017
```

### 3. Run Tests

```bash
python test_extraction.py
```

### 4. Start the Server

```bash
uvicorn app.main:app --reload
```

The server will start at `http://localhost:8000`

## API Endpoints

### POST /extract-memory (Phase 1)

Analyzes a user message and extracts long-term memories.

**Request:**
```json
{
  "message": "I prefer calls after 11 AM"
}
```

**Response:**
```json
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
```

### GET /health

Database health check.

**Response:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### GET /health/llm

LLM connectivity health check.

**Response:**
```json
{
  "status": "healthy",
  "llm": "connected"
}
```

### POST /resolve-conflicts (Phase 2)

Processes new memories and determines actions.

**Request:**
```json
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
```

**Response:**
```json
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
```

### POST /generate-storage-operations (Phase 3)

Converts approved memory actions into database operations.

**Request:**
```json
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
```

**Response:**
```json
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
```

## Memory Types

1. **preference**: Stable user preferences
   - Example: "I prefer calls after 11 AM"

2. **constraint**: Permanent rules or constraints
   - Example: "I never work on weekends"

3. **commitment**: Future obligations or commitments
   - Example: "I will review this monthly"

4. **fact**: Factual statements about the user that remain true
   - Example: "I am allergic to peanuts"

## What NOT to Store

The engine does NOT store:
- Greetings
- Questions
- Temporary emotions
- One-time requests
- Opinions or jokes
- Hypotheticals
- Short-term context

## Validation Rules

1. **Memory Type**: Must be one of the 4 valid types
2. **Key Format**: Must match `short_snake_case` pattern
3. **Confidence Threshold**: Only memories with confidence ≥ 0.5 are included
4. **Maximum Memories**: At most 3 memories per message
5. **Consistency**: If `should_store=true`, memories array must not be empty

## Error Handling

- **422 Unprocessable Entity**: Invalid input (empty message, validation errors)
- **503 Service Unavailable**: LLM API unavailable or rate limited
- **500 Internal Server Error**: Unexpected errors

## Project Structure

```
backend/
├── app/
│   ├── clients/
│   │   ├── __init__.py
│   │   └── llm_client.py          # OpenAI API client
│   ├── models/
│   │   ├── __init__.py
│   │   ├── memory.py              # Memory and MemoryType models
│   │   ├── extraction.py          # Phase 1 Request/Response models
│   │   ├── conflict_resolution.py # Phase 2 models
│   │   └── storage.py             # Phase 3 models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── memory_extraction.py   # Phase 1 extraction logic
│   │   ├── conflict_resolution.py # Phase 2 conflict logic
│   │   └── storage.py             # Phase 3 storage logic
│   ├── utils/
│   │   ├── __init__.py
│   │   └── logger.py              # Logging configuration
│   ├── db/
│   │   ├── __init__.py
│   │   └── mongo.py               # MongoDB connection
│   ├── config.py                  # Configuration management
│   └── main.py                    # FastAPI application
├── requirements.txt
├── .env.example
├── test_extraction.py             # Phase 1 tests
├── test_conflict_resolution.py    # Phase 2 tests
├── test_storage.py                # Phase 3 tests
├── example_usage.py               # Phase 1 examples
├── example_conflict_resolution.py # Phase 2 examples
├── example_storage.py             # Phase 3 examples
├── README.md                      # Main documentation
├── IMPLEMENTATION_SUMMARY.md      # Phase 1 details
├── PHASE2_SUMMARY.md              # Phase 2 details
├── PHASE3_SUMMARY.md              # Phase 3 details
├── CONFLICT_RESOLUTION_README.md  # Phase 2 guide
└── QUICKSTART.md                  # Quick start guide
```

## Testing

Run the model tests:
```bash
python test_extraction.py
```

Run the complete system tests:
```bash
python test_complete_system.py
```

Run conflict resolution tests:
```bash
python test_conflict_resolution.py
```

Run storage tests:
```bash
python test_storage.py
```

Test the API with curl:
```bash
# Phase 1: Extract memories
curl -X POST http://localhost:8000/extract-memory \
  -H "Content-Type: application/json" \
  -d '{"message": "I prefer calls after 11 AM"}'

# Phase 2: Resolve conflicts
curl -X POST http://localhost:8000/resolve-conflicts \
  -H "Content-Type: application/json" \
  -d '{
    "new_memories": [{"type": "preference", "key": "call_time", "value": "after 2 PM", "confidence": 0.95}],
    "existing_memories": [{"id": "mem_123", "type": "preference", "key": "call_time", "value": "after 11 AM", "confidence": 0.9}]
  }'

# Phase 3: Generate storage operations
curl -X POST http://localhost:8000/generate-storage-operations \
  -H "Content-Type: application/json" \
  -d '{
    "actions": [{"action": "insert", "memory": {"type": "preference", "key": "call_time", "value": "after 11 AM", "confidence": 0.9}, "target_memory_id": null}],
    "user_id": "user_123"
  }'
```

## Logging

The application uses structured logging with timestamps. Logs include:
- All incoming requests
- LLM API calls and responses
- Errors with full context
- Confidence filtering decisions

## Conservative Approach

The engine follows a conservative approach:
- When uncertain, it defaults to NOT storing
- Prefers false negatives over false positives
- Ensures high-quality, meaningful memories in the database

## Next Steps

1. ~~Add Phase 2: Conflict Resolution~~ ✅ Complete
2. ~~Add Phase 3: Database Write Agent~~ ✅ Complete
3. Add Phase 4: Database Execution Layer
4. Add property-based tests using Hypothesis
5. Add unit tests for LLM client error handling
6. Add integration tests for the endpoints
7. Implement caching for LLM responses
8. Add monitoring and metrics

## Documentation

- [Main README](README.md) - Overview and quick start
- [Conflict Resolution README](CONFLICT_RESOLUTION_README.md) - Phase 2 details
- [Implementation Summary](IMPLEMENTATION_SUMMARY.md) - Phase 1 technical details
- [Phase 2 Summary](PHASE2_SUMMARY.md) - Phase 2 technical details
- [Phase 3 Summary](PHASE3_SUMMARY.md) - Phase 3 technical details
- [Quick Start Guide](QUICKSTART.md) - Get started in 5 minutes

## License

MIT

# Memory Storage Layer - Requirements (Phase 3)

## Overview
A backend database write agent that converts approved memory actions from Phase 2 into final database operations. This is Phase 3 of the long-form memory system.

## User Stories

### US-1: Action to Operation Conversion
**As a** storage system  
**I want** to convert each action into a specific database operation  
**So that** I can execute the correct database changes

**Acceptance Criteria:**
- 1.1: System supports exactly 4 operations: insert_memory, update_memory, deactivate_memory, no_op
- 1.2: Each action maps to exactly one operation
- 1.3: Invalid operations are rejected

### US-2: Insert Memory Operation
**As a** storage system  
**I want** to create new memory documents with proper metadata  
**So that** new memories are stored correctly

**Acceptance Criteria:**
- 2.1: insert_memory creates a new document in memories collection
- 2.2: Sets is_active = true
- 2.3: Sets created_at and updated_at timestamps
- 2.4: Includes user_id, type, key, value, confidence
- 2.5: Generates unique memory_id

### US-3: Update Memory Operation
**As a** storage system  
**I want** to update existing memory documents  
**So that** memory values and confidence can be refreshed

**Acceptance Criteria:**
- 3.1: update_memory modifies existing document by memory_id
- 3.2: Updates value, confidence, updated_at
- 3.3: Keeps memory_id unchanged
- 3.4: Keeps created_at unchanged
- 3.5: Keeps is_active unchanged

### US-4: Deactivate Memory Operation
**As a** storage system  
**I want** to mark memories as inactive  
**So that** contradicted memories are preserved but not used

**Acceptance Criteria:**
- 4.1: deactivate_memory sets is_active = false
- 4.2: Updates updated_at timestamp
- 4.3: Keeps all other fields unchanged
- 4.4: Memory remains in database (soft delete)

### US-5: No-Op Operation
**As a** storage system  
**I want** to handle discard actions without database changes  
**So that** discarded memories are logged but not stored

**Acceptance Criteria:**
- 5.1: no_op operation performs no database changes
- 5.2: data field is null for no_op
- 5.3: Operation is logged for audit purposes

### US-6: Structured JSON Output
**As a** database executor  
**I want** the agent to output strict JSON format  
**So that** I can reliably execute operations

**Acceptance Criteria:**
- 6.1: Output is valid JSON only (no markdown, no explanations, no extra text)
- 6.2: Output contains "db_operations" array
- 6.3: Each operation contains: operation, memory_id, data
- 6.4: Maximum 3 operations per request
- 6.5: memory_id is null for insert_memory, non-null for update/deactivate

### US-7: Context Preservation
**As a** storage system  
**I want** to include user_id and conversation context  
**So that** memories are associated with the correct user

**Acceptance Criteria:**
- 7.1: System accepts user_id as input
- 7.2: All memory documents include user_id
- 7.3: Optional conversation_id and turn_id can be included
- 7.4: Context is preserved across all operations

## Action to Operation Mapping

| Action Type | Database Operation | memory_id | data |
|-------------|-------------------|-----------|------|
| insert | insert_memory | null | full memory data |
| update | update_memory | existing ID | updated fields |
| deactivate | deactivate_memory | existing ID | minimal data |
| discard | no_op | null | null |

## Example Inputs and Expected Outputs

### Example 1: Insert Action
**Input:**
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
  "user_id": "user_123"
}
```

**Output:**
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

### Example 2: Update Action
**Input:**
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
  ],
  "user_id": "user_123"
}
```

**Output:**
```json
{
  "db_operations": [
    {
      "operation": "update_memory",
      "memory_id": "mem_123",
      "data": {
        "value": "after 2 PM",
        "confidence": 0.95
      }
    }
  ]
}
```

### Example 3: Deactivate Action
**Input:**
```json
{
  "actions": [
    {
      "action": "deactivate",
      "memory": {
        "type": "constraint",
        "key": "weekend_work",
        "value": "I never work on weekends",
        "confidence": 0.85
      },
      "target_memory_id": "mem_456"
    }
  ],
  "user_id": "user_123"
}
```

**Output:**
```json
{
  "db_operations": [
    {
      "operation": "deactivate_memory",
      "memory_id": "mem_456",
      "data": {
        "is_active": false
      }
    }
  ]
}
```

### Example 4: Discard Action (No-Op)
**Input:**
```json
{
  "actions": [
    {
      "action": "discard",
      "memory": {
        "type": "preference",
        "key": "uncertain",
        "value": "maybe",
        "confidence": 0.3
      },
      "target_memory_id": null
    }
  ],
  "user_id": "user_123"
}
```

**Output:**
```json
{
  "db_operations": [
    {
      "operation": "no_op",
      "memory_id": null,
      "data": null
    }
  ]
}
```

## MongoDB Document Schema

### Memory Document
```json
{
  "_id": ObjectId("..."),
  "memory_id": "mem_123",
  "user_id": "user_123",
  "type": "preference",
  "key": "call_time",
  "value": "after 11 AM",
  "confidence": 0.9,
  "is_active": true,
  "created_at": ISODate("2024-01-15T10:30:00Z"),
  "updated_at": ISODate("2024-01-15T10:30:00Z"),
  "conversation_id": "conv_456",
  "turn_id": "turn_789",
  "extracted_from_message": "I prefer calls after 11 AM"
}
```

## Non-Functional Requirements

### NFR-1: Performance
- System should convert up to 3 actions within 100ms

### NFR-2: Atomicity
- All operations for a single request should be atomic (all succeed or all fail)

### NFR-3: Idempotency
- Operations should be idempotent (safe to retry)

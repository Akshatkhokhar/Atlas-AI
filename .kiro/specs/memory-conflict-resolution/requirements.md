# Memory Conflict Resolution Engine - Requirements

## Overview
A backend service that processes newly extracted memories and determines how they should be handled (insert, update, deactivate, or discard) by comparing them against existing active memories for the same user. This is Phase 2 of the long-form memory system.

## User Stories

### US-1: Action Classification
**As a** memory management system  
**I want** to classify each new memory with exactly one action  
**So that** I can handle memory storage consistently

**Acceptance Criteria:**
- 1.1: System supports exactly 4 actions: insert, update, deactivate, discard
- 1.2: Each new memory must be assigned exactly one action
- 1.3: Invalid actions are rejected

### US-2: Duplicate Detection and Update
**As a** memory management system  
**I want** to detect when a new memory has the same type and key as an existing memory  
**So that** I can update the existing memory instead of creating duplicates

**Acceptance Criteria:**
- 2.1: If new memory has same type AND key as existing memory, action is "update"
- 2.2: Update action includes target_memory_id of the existing memory
- 2.3: Updated memory replaces the old value and confidence

### US-3: Contradiction Handling
**As a** memory management system  
**I want** to detect when a new memory contradicts an existing constraint or preference  
**So that** I can deactivate the old memory and insert the new one

**Acceptance Criteria:**
- 3.1: System detects contradictions between new and existing memories
- 3.2: When contradiction detected, old memory is marked for deactivation
- 3.3: New memory is marked for insertion
- 3.4: Both actions are included in the output

### US-4: Confidence-Based Filtering
**As a** memory management system  
**I want** to discard memories with low confidence  
**So that** only reliable memories are stored

**Acceptance Criteria:**
- 4.1: Memories with confidence < 0.5 are marked as "discard"
- 4.2: Discard action includes the memory for logging purposes
- 4.3: Discarded memories are never stored

### US-5: Redundancy Detection
**As a** memory management system  
**I want** to detect when a new memory is redundant with existing memories  
**So that** I avoid storing duplicate information

**Acceptance Criteria:**
- 5.1: System detects when new memory is semantically redundant
- 5.2: Redundant memories are marked as "discard"
- 5.3: System does NOT merge unrelated memories

### US-6: Structured JSON Output
**As a** downstream storage system  
**I want** the engine to output strict JSON format  
**So that** I can reliably parse and execute actions

**Acceptance Criteria:**
- 6.1: Output is valid JSON only (no markdown, no explanations, no extra text)
- 6.2: Output contains "actions" array
- 6.3: Each action contains: action, memory, target_memory_id
- 6.4: Maximum 3 actions per request
- 6.5: target_memory_id is null for insert/discard, non-null for update/deactivate

### US-7: Batch Processing
**As a** memory management system  
**I want** to process multiple new memories at once  
**So that** I can efficiently handle batch extractions

**Acceptance Criteria:**
- 7.1: System accepts a list of new memories
- 7.2: System accepts a list of existing active memories
- 7.3: System processes all new memories and returns actions for each
- 7.4: Processing is deterministic and consistent

## Example Inputs and Expected Outputs

### Example 1: Insert New Memory
**Input:**
```json
{
  "new_memories": [
    {
      "type": "preference",
      "key": "call_time",
      "value": "after 11 AM",
      "confidence": 0.9
    }
  ],
  "existing_memories": []
}
```

**Output:**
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
  ]
}
```

### Example 2: Update Existing Memory
**Input:**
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

**Output:**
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

### Example 3: Contradiction - Deactivate and Insert
**Input:**
```json
{
  "new_memories": [
    {
      "type": "constraint",
      "key": "weekend_work",
      "value": "I work on weekends now",
      "confidence": 0.9
    }
  ],
  "existing_memories": [
    {
      "id": "mem_456",
      "type": "constraint",
      "key": "weekend_work",
      "value": "I never work on weekends",
      "confidence": 0.85
    }
  ]
}
```

**Output:**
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
    },
    {
      "action": "insert",
      "memory": {
        "type": "constraint",
        "key": "weekend_work",
        "value": "I work on weekends now",
        "confidence": 0.9
      },
      "target_memory_id": null
    }
  ]
}
```

### Example 4: Discard Low Confidence
**Input:**
```json
{
  "new_memories": [
    {
      "type": "preference",
      "key": "uncertain_pref",
      "value": "maybe something",
      "confidence": 0.3
    }
  ],
  "existing_memories": []
}
```

**Output:**
```json
{
  "actions": [
    {
      "action": "discard",
      "memory": {
        "type": "preference",
        "key": "uncertain_pref",
        "value": "maybe something",
        "confidence": 0.3
      },
      "target_memory_id": null
    }
  ]
}
```

## Non-Functional Requirements

### NFR-1: Performance
- System should process up to 10 memories within 1 second

### NFR-2: Accuracy
- System should correctly identify duplicates 100% of the time (same type + key)
- System should detect contradictions with >85% accuracy

### NFR-3: Conservative Approach
- When uncertain about redundancy, prefer to insert
- When uncertain about contradictions, prefer to insert both
- Prefer false positives (storing) over false negatives (discarding)

# Memory Storage Layer - Design Document

## Overview

The Memory Storage Layer is Phase 3 of the long-form memory system. It converts approved memory actions from the conflict resolution phase into concrete MongoDB database operations. This layer acts as a translation bridge between high-level memory actions (insert, update, deactivate, discard) and low-level database operations.

The system receives structured action requests containing user context and memory data, then outputs a strict JSON format containing database operations ready for execution. Each operation is mapped to specific MongoDB commands that maintain data integrity and consistency.

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Storage Layer Service                     │
│                                                              │
│  ┌────────────────┐      ┌──────────────────┐              │
│  │ Action Parser  │─────▶│ Operation Mapper │              │
│  └────────────────┘      └──────────────────┘              │
│         │                         │                          │
│         │                         ▼                          │
│         │              ┌──────────────────┐                 │
│         │              │ Data Transformer │                 │
│         │              └──────────────────┘                 │
│         │                         │                          │
│         ▼                         ▼                          │
│  ┌────────────────────────────────────────┐                │
│  │       JSON Output Generator            │                │
│  └────────────────────────────────────────┘                │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
                ┌──────────────────┐
                │  MongoDB Client  │
                └──────────────────┘
                          │
                          ▼
                ┌──────────────────┐
                │ memories_col     │
                └──────────────────┘
```

### Component Responsibilities

1. **Action Parser**: Validates incoming action requests and extracts action details
2. **Operation Mapper**: Maps each action type to its corresponding database operation
3. **Data Transformer**: Prepares data payloads for each operation type
4. **JSON Output Generator**: Constructs the final JSON response with strict formatting
5. **MongoDB Client**: Executes the database operations (external to this service)

### Data Flow

1. Client sends action request with user_id and list of actions
2. Action Parser validates request structure and action types
3. Operation Mapper determines database operation for each action
4. Data Transformer builds operation-specific data payloads
5. JSON Output Generator creates structured response
6. Response returned to client for execution

## Components and Interfaces

### Input Models

```python
class StorageRequest(BaseModel):
    """Input request containing actions to convert to database operations."""
    actions: List[Action]  # From conflict resolution phase
    user_id: str
    conversation_id: Optional[str] = None
    turn_id: Optional[str] = None
```

### Output Models

```python
class DatabaseOperation(BaseModel):
    """Represents a single database operation to execute."""
    operation: OperationType  # insert_memory, update_memory, deactivate_memory, no_op
    memory_id: Optional[str]  # null for insert/no_op, required for update/deactivate
    data: Optional[Dict[str, Any]]  # operation-specific data payload

class StorageResponse(BaseModel):
    """Output response containing database operations."""
    db_operations: List[DatabaseOperation]  # max 3 operations
```

### Operation Types

```python
class OperationType(str, Enum):
    """Enum for the 4 database operation types."""
    INSERT_MEMORY = "insert_memory"
    UPDATE_MEMORY = "update_memory"
    DEACTIVATE_MEMORY = "deactivate_memory"
    NO_OP = "no_op"
```

### Service Interface

```python
class MemoryStorageService:
    """Service for converting actions to database operations."""
    
    def convert_actions_to_operations(
        self,
        actions: List[Action],
        user_id: str,
        conversation_id: Optional[str] = None,
        turn_id: Optional[str] = None
    ) -> StorageResponse:
        """
        Convert memory actions to database operations.
        
        Args:
            actions: List of actions from conflict resolution
            user_id: User identifier
            conversation_id: Optional conversation context
            turn_id: Optional turn context
            
        Returns:
            StorageResponse with db_operations list
            
        Raises:
            ValueError: If actions list exceeds 3 items
            ValueError: If action type is invalid
        """
        pass
```

### Action to Operation Mapping

| Action Type | Operation Type | memory_id | data Contents |
|-------------|---------------|-----------|---------------|
| insert | insert_memory | null | user_id, type, key, value, confidence, is_active=true |
| update | update_memory | existing ID | value, confidence |
| deactivate | deactivate_memory | existing ID | is_active=false |
| discard | no_op | null | null |

## Data Models

### MongoDB Memory Document

```python
{
    "_id": ObjectId("..."),              # MongoDB internal ID
    "memory_id": str,                    # Application-level unique ID (e.g., "mem_123")
    "user_id": str,                      # User identifier
    "type": str,                         # "preference" | "constraint" | "commitment" | "fact"
    "key": str,                          # Short snake_case identifier
    "value": str,                        # Natural language description
    "confidence": float,                 # 0.0 to 1.0
    "is_active": bool,                   # true for active, false for deactivated
    "created_at": datetime,              # ISO timestamp of creation
    "updated_at": datetime,              # ISO timestamp of last update
    "conversation_id": Optional[str],    # Optional conversation context
    "turn_id": Optional[str],            # Optional turn context
    "extracted_from_message": Optional[str]  # Optional source message
}
```

### Operation Data Payloads

**Insert Memory Data:**
```python
{
    "user_id": str,
    "type": str,
    "key": str,
    "value": str,
    "confidence": float,
    "is_active": true,
    "conversation_id": Optional[str],
    "turn_id": Optional[str]
}
```

**Update Memory Data:**
```python
{
    "value": str,
    "confidence": float
}
```

**Deactivate Memory Data:**
```python
{
    "is_active": false
}
```

**No-Op Data:**
```python
null
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Action to Operation Type Mapping
*For any* valid action (insert, update, deactivate, discard), the system should produce exactly one operation of the correct type (insert_memory, update_memory, deactivate_memory, no_op respectively), and reject any invalid action types.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Insert Operation Data Completeness
*For any* insert action, the generated operation data should contain all required fields (user_id, type, key, value, confidence) and is_active should be set to true.

**Validates: Requirements 2.2, 2.4, 7.2**

### Property 3: Update Operation Data Contents
*For any* update action, the generated operation data should contain exactly value and confidence fields, and should NOT contain is_active field.

**Validates: Requirements 3.2, 3.5**

### Property 4: Update Operation Preserves Memory ID
*For any* update action with target_memory_id, the generated operation should have memory_id equal to the target_memory_id from the action.

**Validates: Requirements 3.3**

### Property 5: Deactivate Operation Data Contents
*For any* deactivate action, the generated operation data should contain only the is_active field set to false, and no other fields.

**Validates: Requirements 4.1, 4.3**

### Property 6: No-Op Operation Has Null Data
*For any* discard action, the generated operation should have operation type no_op and data field set to null.

**Validates: Requirements 5.2**

### Property 7: Output Structure Validity
*For any* valid request, the output should be a valid JSON object containing a db_operations array, where each operation has operation, memory_id, and data fields.

**Validates: Requirements 6.1, 6.2, 6.3**

### Property 8: Maximum Operations Limit
*For any* request with more than 3 actions, the system should reject the request with a validation error.

**Validates: Requirements 6.4**

### Property 9: Context Preservation in Insert Operations
*For any* insert action where conversation_id or turn_id are provided in the request, these context fields should appear in the generated operation data.

**Validates: Requirements 7.3**

### Property 10: Memory ID Null/Non-Null Consistency
*For any* insert or no_op operation, memory_id should be null; for any update or deactivate operation, memory_id should be non-null.

**Validates: Requirements 6.5**

## Error Handling

### Validation Errors

The system validates input at multiple levels:

1. **Request Level Validation**
   - Maximum 3 actions per request
   - Required fields: actions list, user_id
   - Optional fields: conversation_id, turn_id

2. **Action Level Validation**
   - Valid action type (insert, update, deactivate, discard)
   - Valid memory structure (type, key, value, confidence)
   - Consistent target_memory_id (null for insert/discard, non-null for update/deactivate)

3. **Data Level Validation**
   - Memory type must be one of: preference, constraint, commitment, fact
   - Key must be snake_case format
   - Confidence must be between 0.0 and 1.0
   - Value must be non-empty string

### Error Response Format

```python
{
    "error": str,           # Error type
    "message": str,         # Human-readable error message
    "details": Optional[Dict]  # Additional error context
}
```

### Error Types

- **ValidationError**: Invalid input structure or values
- **ActionLimitExceeded**: More than 3 actions in request
- **InvalidActionType**: Action type not in allowed set
- **InconsistentTargetID**: target_memory_id doesn't match action type requirements

### Error Handling Strategy

1. **Fail Fast**: Validate all inputs before processing any actions
2. **Atomic Processing**: Either all actions convert successfully or none do
3. **Clear Messages**: Provide specific error messages indicating what failed
4. **No Partial Results**: Never return partial operation lists

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit tests and property-based tests to ensure comprehensive coverage:

- **Unit Tests**: Verify specific examples, edge cases, and error conditions
- **Property Tests**: Verify universal properties across all inputs

Both approaches are complementary and necessary for complete validation.

### Property-Based Testing

**Library**: Use `hypothesis` for Python property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test references its design document property
- Tag format: `# Feature: memory-storage-layer, Property {number}: {property_text}`

**Property Test Coverage**:
1. Action to operation type mapping (Property 1)
2. Insert operation data completeness (Property 2)
3. Update operation data contents (Property 3)
4. Update operation preserves memory ID (Property 4)
5. Deactivate operation data contents (Property 5)
6. No-op operation has null data (Property 6)
7. Output structure validity (Property 7)
8. Maximum operations limit (Property 8)
9. Context preservation in insert operations (Property 9)
10. Memory ID null/non-null consistency (Property 10)

### Unit Testing

**Focus Areas**:
- Specific examples from requirements document
- Edge cases (empty strings, boundary values)
- Error conditions (invalid action types, missing fields)
- Integration with existing models (Action, Memory, StoredMemory)

**Example Test Cases**:
- Insert action with all fields → correct operation generated
- Update action with target_memory_id → correct operation with preserved ID
- Deactivate action → operation with only is_active field
- Discard action → no_op operation with null data
- Request with 4 actions → validation error
- Invalid action type → validation error
- Missing user_id → validation error

### Integration Testing

**Scenarios**:
1. End-to-end flow: action request → operation response → JSON serialization
2. Multiple actions in single request (mixed types)
3. Context preservation across all operation types
4. Error handling and recovery

### Test Data Generators

For property-based testing, create generators for:
- Valid actions (all 4 types)
- Valid memories (all 4 types)
- Valid user IDs
- Valid memory IDs
- Optional context fields (conversation_id, turn_id)

## Implementation Notes

### MongoDB Integration

The storage layer does NOT execute database operations directly. It only generates operation specifications. A separate database executor service will:

1. Receive the StorageResponse
2. Parse each DatabaseOperation
3. Execute corresponding MongoDB commands
4. Handle timestamps (created_at, updated_at)
5. Generate unique memory_ids for inserts
6. Ensure atomicity and idempotency

### Timestamp Handling

Timestamps are NOT generated by the storage layer:
- `created_at`: Set by database executor on insert
- `updated_at`: Set by database executor on insert/update/deactivate

### Memory ID Generation

Memory IDs are NOT generated by the storage layer:
- Insert operations have `memory_id: null`
- Database executor generates unique IDs (e.g., "mem_123")
- Update/deactivate operations use existing IDs from actions

### Atomicity

The storage layer ensures atomic conversion:
- All actions convert successfully, or none do
- No partial operation lists returned
- Validation errors prevent any processing

The database executor ensures atomic execution:
- All operations execute successfully, or none do
- Use MongoDB transactions for multi-operation requests
- Rollback on any operation failure

### Idempotency

Operations should be idempotent at the database level:
- Insert: Check if memory with same key exists before inserting
- Update: Update only if memory exists and is active
- Deactivate: Set is_active=false (safe to repeat)
- No-op: No database changes (inherently idempotent)

### Performance Considerations

- Maximum 3 operations per request limits processing time
- Simple mapping logic ensures <100ms conversion time
- No external API calls or complex computations
- Pydantic validation is fast and efficient

### Future Enhancements

Potential future improvements:
1. Batch processing for multiple users
2. Operation prioritization and ordering
3. Conflict detection at storage layer
4. Audit logging for all operations
5. Metrics and monitoring integration

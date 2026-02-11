# Memory Conflict Resolution Engine - Design Document

## Overview

The Memory Conflict Resolution Engine is a backend service that processes newly extracted memories and determines how to handle them by comparing against existing active memories. It acts as Phase 2 of the long-form memory system, sitting between memory extraction (Phase 1) and memory storage (Phase 3).

The engine receives a batch of new memories from the extraction service and a list of existing active memories for the user, then outputs a structured list of actions (insert, update, deactivate, discard) that the storage layer should execute.

## Architecture

### High-Level Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Memory Extraction                         │
│                      (Phase 1)                               │
└──────────────────────┬──────────────────────────────────────┘
                       │ New memories
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Conflict Resolution Engine                      │
│                      (Phase 2)                               │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  1. Confidence Filter                                │  │
│  │     - Discard memories with confidence < 0.5         │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  2. Duplicate Detector                               │  │
│  │     - Match by type + key                            │  │
│  │     - Generate "update" actions                      │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  3. Contradiction Detector (LLM-based)               │  │
│  │     - Semantic analysis of conflicts                 │  │
│  │     - Generate "deactivate" + "insert" actions       │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  4. Redundancy Detector (LLM-based)                  │  │
│  │     - Semantic similarity analysis                   │  │
│  │     - Generate "discard" actions for redundant       │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  5. Default to Insert                                │  │
│  │     - Remaining memories get "insert" action         │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────┬──────────────────────────────────────┘
                       │ Actions list
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Memory Storage                            │
│                      (Phase 3)                               │
└─────────────────────────────────────────────────────────────┘
```

### Processing Pipeline

The engine processes memories through a sequential pipeline where each stage can classify a memory with an action. Once a memory is classified, it exits the pipeline:

1. **Confidence Filter**: Discard low-confidence memories (< 0.5)
2. **Duplicate Detector**: Detect exact matches (same type + key) → update
3. **Contradiction Detector**: Detect semantic conflicts → deactivate old + insert new
4. **Redundancy Detector**: Detect semantic redundancy → discard
5. **Default Handler**: Remaining memories → insert

## Components and Interfaces

### 1. ConflictResolutionRequest (Input Model)

```python
class ConflictResolutionRequest(BaseModel):
    """
    Input to the conflict resolution engine.
    
    Attributes:
        new_memories: List of newly extracted memories to process
        existing_memories: List of currently active memories for the user
    """
    new_memories: List[Memory]
    existing_memories: List[StoredMemory]
```

### 2. StoredMemory (Data Model)

```python
class StoredMemory(BaseModel):
    """
    Represents a memory that is already stored in the database.
    Extends Memory with an ID field.
    
    Attributes:
        id: Unique identifier for the stored memory
        type: Memory type (preference, constraint, commitment, fact)
        key: Short snake_case identifier
        value: Natural language description
        confidence: Confidence score (0.0 to 1.0)
    """
    id: str
    type: MemoryType
    key: str
    value: str
    confidence: float
```

### 3. Action (Data Model)

```python
class ActionType(str, Enum):
    """Enum for the 4 allowed action types."""
    INSERT = "insert"
    UPDATE = "update"
    DEACTIVATE = "deactivate"
    DISCARD = "discard"


class Action(BaseModel):
    """
    Represents a single action to be taken on a memory.
    
    Attributes:
        action: The action type (insert, update, deactivate, discard)
        memory: The memory object involved in the action
        target_memory_id: ID of existing memory (for update/deactivate), null otherwise
    """
    action: ActionType
    memory: Memory
    target_memory_id: Optional[str] = None
    
    @field_validator('target_memory_id')
    @classmethod
    def validate_target_id_consistency(cls, v, info):
        """
        Validate consistency between action type and target_memory_id:
        - insert/discard: target_memory_id must be None
        - update/deactivate: target_memory_id must not be None
        """
        action = info.data.get('action')
        if action in [ActionType.INSERT, ActionType.DISCARD] and v is not None:
            raise ValueError(f'{action} action must have target_memory_id=None')
        if action in [ActionType.UPDATE, ActionType.DEACTIVATE] and v is None:
            raise ValueError(f'{action} action must have non-null target_memory_id')
        return v
```

### 4. ConflictResolutionResponse (Output Model)

```python
class ConflictResolutionResponse(BaseModel):
    """
    Output from the conflict resolution engine.
    
    Attributes:
        actions: List of actions to execute (max 3 per request)
    """
    actions: List[Action] = Field(..., max_length=3)
```

### 5. ConflictResolutionService (Core Service)

```python
class ConflictResolutionService:
    """
    Core service that orchestrates the conflict resolution pipeline.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the service with an LLM client for semantic analysis.
        
        Args:
            llm_client: Client for making LLM API calls
        """
        self.llm_client = llm_client
        self.confidence_filter = ConfidenceFilter()
        self.duplicate_detector = DuplicateDetector()
        self.contradiction_detector = ContradictionDetector(llm_client)
        self.redundancy_detector = RedundancyDetector(llm_client)
    
    def resolve_conflicts(
        self,
        new_memories: List[Memory],
        existing_memories: List[StoredMemory]
    ) -> ConflictResolutionResponse:
        """
        Process new memories and determine actions for each.
        
        Args:
            new_memories: List of newly extracted memories
            existing_memories: List of currently active memories
            
        Returns:
            ConflictResolutionResponse with list of actions
        """
        actions = []
        
        for new_memory in new_memories:
            # Pipeline: each stage can classify the memory
            action = None
            
            # Stage 1: Confidence filter
            if self.confidence_filter.should_discard(new_memory):
                action = Action(
                    action=ActionType.DISCARD,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            # Stage 2: Duplicate detection
            elif (duplicate := self.duplicate_detector.find_duplicate(
                new_memory, existing_memories
            )):
                action = Action(
                    action=ActionType.UPDATE,
                    memory=new_memory,
                    target_memory_id=duplicate.id
                )
            
            # Stage 3: Contradiction detection
            elif (contradiction := self.contradiction_detector.find_contradiction(
                new_memory, existing_memories
            )):
                # Generate two actions: deactivate old, insert new
                actions.append(Action(
                    action=ActionType.DEACTIVATE,
                    memory=Memory(
                        type=contradiction.type,
                        key=contradiction.key,
                        value=contradiction.value,
                        confidence=contradiction.confidence
                    ),
                    target_memory_id=contradiction.id
                ))
                action = Action(
                    action=ActionType.INSERT,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            # Stage 4: Redundancy detection
            elif self.redundancy_detector.is_redundant(
                new_memory, existing_memories
            ):
                action = Action(
                    action=ActionType.DISCARD,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            # Stage 5: Default to insert
            else:
                action = Action(
                    action=ActionType.INSERT,
                    memory=new_memory,
                    target_memory_id=None
                )
            
            if action:
                actions.append(action)
        
        return ConflictResolutionResponse(actions=actions)
```

### 6. ConfidenceFilter

```python
class ConfidenceFilter:
    """
    Filters out memories with low confidence scores.
    """
    
    CONFIDENCE_THRESHOLD = 0.5
    
    def should_discard(self, memory: Memory) -> bool:
        """
        Check if memory should be discarded due to low confidence.
        
        Args:
            memory: The memory to check
            
        Returns:
            True if confidence < 0.5, False otherwise
        """
        return memory.confidence < self.CONFIDENCE_THRESHOLD
```

### 7. DuplicateDetector

```python
class DuplicateDetector:
    """
    Detects exact duplicates based on type and key matching.
    """
    
    def find_duplicate(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> Optional[StoredMemory]:
        """
        Find an existing memory with the same type and key.
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            The matching StoredMemory if found, None otherwise
        """
        for existing in existing_memories:
            if (existing.type == new_memory.type and 
                existing.key == new_memory.key):
                return existing
        return None
```

### 8. ContradictionDetector

```python
class ContradictionDetector:
    """
    Detects semantic contradictions using LLM analysis.
    """
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def find_contradiction(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> Optional[StoredMemory]:
        """
        Find an existing memory that contradicts the new memory.
        
        Uses LLM to perform semantic analysis. Only checks memories
        of the same type (constraints and preferences can contradict
        within their own types).
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            The contradicting StoredMemory if found, None otherwise
        """
        # Only check memories of the same type
        same_type_memories = [
            m for m in existing_memories 
            if m.type == new_memory.type
        ]
        
        if not same_type_memories:
            return None
        
        # Use LLM to detect contradictions
        prompt = self._build_contradiction_prompt(
            new_memory, same_type_memories
        )
        
        response = self.llm_client.analyze_contradiction(prompt)
        
        # Parse LLM response to find contradicting memory
        if response.has_contradiction:
            return self._find_memory_by_id(
                response.contradicting_id,
                same_type_memories
            )
        
        return None
    
    def _build_contradiction_prompt(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> str:
        """Build prompt for LLM contradiction detection."""
        # Implementation details in code
        pass
```

### 9. RedundancyDetector

```python
class RedundancyDetector:
    """
    Detects semantic redundancy using LLM analysis.
    """
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def is_redundant(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> bool:
        """
        Check if new memory is semantically redundant with existing memories.
        
        Uses LLM to perform semantic similarity analysis. A memory is
        redundant if it conveys the same information as an existing memory.
        
        Conservative approach: when uncertain, returns False (prefer to insert).
        
        Args:
            new_memory: The new memory to check
            existing_memories: List of existing memories
            
        Returns:
            True if redundant, False otherwise
        """
        if not existing_memories:
            return False
        
        # Use LLM to detect redundancy
        prompt = self._build_redundancy_prompt(
            new_memory, existing_memories
        )
        
        response = self.llm_client.analyze_redundancy(prompt)
        
        return response.is_redundant
    
    def _build_redundancy_prompt(
        self,
        new_memory: Memory,
        existing_memories: List[StoredMemory]
    ) -> str:
        """Build prompt for LLM redundancy detection."""
        # Implementation details in code
        pass
```

### 10. LLMClient Extensions

The existing `LLMClient` will be extended with two new methods:

```python
class ContradictionAnalysisResponse(BaseModel):
    """Response from LLM contradiction analysis."""
    has_contradiction: bool
    contradicting_id: Optional[str] = None
    reasoning: str


class RedundancyAnalysisResponse(BaseModel):
    """Response from LLM redundancy analysis."""
    is_redundant: bool
    reasoning: str


class LLMClient:
    # ... existing methods ...
    
    def analyze_contradiction(
        self,
        prompt: str
    ) -> ContradictionAnalysisResponse:
        """
        Analyze if a new memory contradicts existing memories.
        
        Args:
            prompt: Formatted prompt with new and existing memories
            
        Returns:
            ContradictionAnalysisResponse with analysis results
        """
        # Implementation with retry logic
        pass
    
    def analyze_redundancy(
        self,
        prompt: str
    ) -> RedundancyAnalysisResponse:
        """
        Analyze if a new memory is redundant with existing memories.
        
        Args:
            prompt: Formatted prompt with new and existing memories
            
        Returns:
            RedundancyAnalysisResponse with analysis results
        """
        # Implementation with retry logic
        pass
```

## Data Models

### Memory (Existing)

```python
class Memory(BaseModel):
    type: MemoryType  # preference, constraint, commitment, fact
    key: str          # short_snake_case identifier
    value: str        # natural language description
    confidence: float # 0.0 to 1.0
```

### StoredMemory (New)

```python
class StoredMemory(BaseModel):
    id: str           # unique identifier (e.g., "mem_123")
    type: MemoryType
    key: str
    value: str
    confidence: float
```

### Action (New)

```python
class Action(BaseModel):
    action: ActionType           # insert, update, deactivate, discard
    memory: Memory               # the memory object
    target_memory_id: Optional[str]  # null for insert/discard
```

### ConflictResolutionRequest (New)

```python
class ConflictResolutionRequest(BaseModel):
    new_memories: List[Memory]
    existing_memories: List[StoredMemory]
```

### ConflictResolutionResponse (New)

```python
class ConflictResolutionResponse(BaseModel):
    actions: List[Action]  # max 3 actions
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: All new memories are processed
*For any* list of new memories and existing memories, the conflict resolution engine should return exactly one action for each new memory (unless the maximum of 3 actions is reached).
**Validates: Requirements 7.3**

### Property 2: Duplicate detection triggers update with correct target
*For any* new memory that has the same type AND key as an existing memory, the action should be "update" and the target_memory_id should match the existing memory's id.
**Validates: Requirements 2.1, 2.2**

### Property 3: Contradiction triggers deactivate and insert
*For any* new memory that contradicts an existing memory (detected via semantic analysis), the output should contain both a "deactivate" action for the old memory (with correct target_memory_id) and an "insert" action for the new memory.
**Validates: Requirements 3.2, 3.3, 3.4**

### Property 4: Low confidence memories are discarded
*For any* memory with confidence < 0.5, the action should be "discard" and the memory object should be included in the action.
**Validates: Requirements 4.1, 4.2**

### Property 5: Redundant memories are discarded
*For any* new memory that is semantically redundant with existing memories (detected via semantic analysis), the action should be "discard".
**Validates: Requirements 5.1, 5.2**

### Property 6: Unrelated memories are not merged
*For any* set of memories that are semantically unrelated, the system should not mark them as redundant or contradictory.
**Validates: Requirements 5.3**

### Property 7: Action limit is enforced
*For any* input, the output should contain at most 3 actions.
**Validates: Requirements 6.4**

### Property 8: Target memory ID consistency
*For any* action in the output:
- If action is "insert" or "discard", target_memory_id must be null
- If action is "update" or "deactivate", target_memory_id must be non-null
**Validates: Requirements 6.5**

### Property 9: Action types are valid
*For any* action in the output, the action type must be one of: insert, update, deactivate, discard.
**Validates: Requirements 1.1**

## Error Handling

### LLM API Failures

The system depends on LLM calls for contradiction and redundancy detection. When LLM calls fail:

1. **Retry Logic**: Use exponential backoff (already implemented in LLMClient)
2. **Conservative Fallback**: If all retries fail, default to "insert" action
3. **Logging**: Log all LLM failures with full context
4. **Error Propagation**: If critical failures occur, return HTTP 503

### Invalid Input Handling

1. **Empty Lists**: If new_memories is empty, return empty actions list
2. **Invalid Memory Format**: Pydantic validation will reject invalid memories (HTTP 422)
3. **Missing Fields**: Pydantic validation will reject incomplete data (HTTP 422)

### Edge Cases

1. **Multiple Duplicates**: If a new memory matches multiple existing memories (shouldn't happen with proper data), match the first one found
2. **Both Contradiction and Redundancy**: Contradiction detection runs first, so contradictions take precedence
3. **Confidence Exactly 0.5**: Memories with confidence = 0.5 are NOT discarded (threshold is < 0.5)
4. **Maximum Actions Exceeded**: If processing would generate more than 3 actions, stop processing and return the first 3

## Testing Strategy

### Dual Testing Approach

The testing strategy uses both unit tests and property-based tests:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs
- Both are complementary and necessary for comprehensive coverage

### Unit Testing Focus

Unit tests should focus on:
- Specific examples from requirements (insert, update, deactivate, discard scenarios)
- Edge cases (confidence = 0.5, empty lists, multiple duplicates)
- Error conditions (LLM failures, invalid input)
- Integration points between components

Avoid writing too many unit tests - property-based tests handle covering lots of inputs.

### Property-Based Testing

Use **Hypothesis** library for property-based testing in Python.

**Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: memory-conflict-resolution, Property {number}: {property_text}`

**Property Test Coverage**:
- Each correctness property (1-9) must be implemented as a property-based test
- Generate random memories with varying types, keys, values, and confidence scores
- Generate random existing memory sets
- Verify properties hold across all generated inputs

**Example Property Test Structure**:

```python
from hypothesis import given, strategies as st
import hypothesis

# Feature: memory-conflict-resolution, Property 4: Low confidence memories are discarded
@given(
    confidence=st.floats(min_value=0.0, max_value=0.49),
    memory_type=st.sampled_from(list(MemoryType)),
    key=st.text(min_size=1, alphabet=st.characters(whitelist_categories=('Ll',))),
    value=st.text(min_size=1)
)
@hypothesis.settings(max_examples=100)
def test_low_confidence_memories_discarded(confidence, memory_type, key, value):
    """Property 4: For any memory with confidence < 0.5, action should be discard."""
    # Test implementation
    pass
```

### LLM Testing Considerations

For contradiction and redundancy detection:
- **Mock LLM responses** in unit tests for deterministic testing
- **Property tests** should use mocked LLM with controlled responses
- **Integration tests** can use real LLM calls (marked as slow tests)
- Test both positive cases (contradiction/redundancy detected) and negative cases (not detected)

### Test Organization

```
backend/
├── tests/
│   ├── unit/
│   │   ├── test_confidence_filter.py
│   │   ├── test_duplicate_detector.py
│   │   ├── test_contradiction_detector.py
│   │   ├── test_redundancy_detector.py
│   │   └── test_conflict_resolution_service.py
│   ├── property/
│   │   ├── test_properties_1_to_3.py
│   │   ├── test_properties_4_to_6.py
│   │   └── test_properties_7_to_9.py
│   └── integration/
│       └── test_conflict_resolution_endpoint.py
```

## Implementation Notes

### Conservative Approach

The system follows a conservative approach as specified in NFR-3:
- When uncertain about redundancy, prefer to insert
- When uncertain about contradictions, prefer to insert both
- Prefer false positives (storing) over false negatives (discarding)

This is implemented by:
1. LLM prompts that emphasize conservative analysis
2. Fallback to "insert" action when LLM calls fail
3. High confidence thresholds for redundancy detection

### Performance Considerations

Per NFR-1, the system should process up to 10 memories within 1 second:
- Duplicate detection is O(n*m) where n=new memories, m=existing memories
- LLM calls are the bottleneck (contradiction and redundancy detection)
- Consider batching LLM calls or caching results for performance
- May need to limit existing_memories list size for large user memory sets

### LLM Prompt Design

**Contradiction Detection Prompt**:
```
You are analyzing whether a new memory contradicts existing memories.

New memory:
- Type: {type}
- Key: {key}
- Value: {value}

Existing memories of the same type:
{list of existing memories}

Determine if the new memory contradicts any existing memory. A contradiction means they cannot both be true at the same time.

Be conservative: only mark as contradiction if there is a clear conflict.

Respond with JSON:
{
  "has_contradiction": true/false,
  "contradicting_id": "mem_id" or null,
  "reasoning": "explanation"
}
```

**Redundancy Detection Prompt**:
```
You are analyzing whether a new memory is redundant with existing memories.

New memory:
- Type: {type}
- Key: {key}
- Value: {value}

Existing memories:
{list of existing memories}

Determine if the new memory conveys the same information as any existing memory. Redundant means the new memory adds no new information.

Be conservative: only mark as redundant if the information is clearly the same.

Respond with JSON:
{
  "is_redundant": true/false,
  "reasoning": "explanation"
}
```

## API Endpoint

### POST /resolve-conflicts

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

**Error Responses:**
- **422 Unprocessable Entity**: Invalid input format
- **503 Service Unavailable**: LLM service unavailable
- **500 Internal Server Error**: Unexpected errors

## Integration with Existing System

The conflict resolution engine integrates with the existing memory extraction system:

1. **Phase 1 (Extraction)** → Outputs `List[Memory]`
2. **Phase 2 (Conflict Resolution)** → Inputs `List[Memory]` + `List[StoredMemory]`, outputs `List[Action]`
3. **Phase 3 (Storage)** → Inputs `List[Action]`, executes them against MongoDB

The engine is stateless and does not directly interact with the database. It receives existing memories as input and outputs actions for the storage layer to execute.

## Future Enhancements

1. **Batch LLM Calls**: Process multiple contradiction/redundancy checks in a single LLM call
2. **Caching**: Cache LLM responses for identical memory comparisons
3. **Confidence Adjustment**: Adjust confidence scores based on contradiction/redundancy analysis
4. **Merge Actions**: Support merging multiple memories into one
5. **Temporal Reasoning**: Consider timestamps for handling time-sensitive contradictions
6. **User Preferences**: Allow users to configure confidence thresholds and conservative settings

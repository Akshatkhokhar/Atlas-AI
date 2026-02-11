# Implementation Plan: Memory Conflict Resolution Engine

## Overview

This implementation plan breaks down the memory conflict resolution engine into incremental, testable steps. The engine processes newly extracted memories and determines actions (insert, update, deactivate, discard) by comparing against existing memories. Each task builds on previous work, with property-based tests integrated throughout to validate correctness early.

## Tasks

- [ ] 1. Create data models and validation
  - [x] 1.1 Create StoredMemory model extending Memory with id field
    - Add StoredMemory class in `app/models/memory.py`
    - Include validation for id field format
    - _Requirements: US-2 (2.1, 2.2), US-3 (3.1, 3.2)_
  
  - [x] 1.2 Create Action and ActionType models
    - Add ActionType enum with 4 values: insert, update, deactivate, discard
    - Add Action model with action, memory, and target_memory_id fields
    - Implement validator for target_memory_id consistency (null for insert/discard, non-null for update/deactivate)
    - _Requirements: US-1 (1.1, 1.2, 1.3), US-6 (6.3, 6.5)_
  
  - [x] 1.3 Create ConflictResolutionRequest and ConflictResolutionResponse models
    - Add ConflictResolutionRequest with new_memories and existing_memories fields
    - Add ConflictResolutionResponse with actions field (max 3 items)
    - _Requirements: US-6 (6.2, 6.4), US-7 (7.1, 7.2)_
  
  - [ ]* 1.4 Write property test for Action model validation
    - **Property 8: Target memory ID consistency**
    - **Validates: Requirements 6.5**
    - Test that insert/discard actions have null target_memory_id
    - Test that update/deactivate actions have non-null target_memory_id
  
  - [ ]* 1.5 Write property test for action type validity
    - **Property 9: Action types are valid**
    - **Validates: Requirements 1.1**
    - Test that all actions use valid ActionType enum values

- [ ] 2. Implement ConfidenceFilter component
  - [x] 2.1 Create ConfidenceFilter class
    - Implement `should_discard(memory: Memory) -> bool` method
    - Use threshold of 0.5 (confidence < 0.5 returns True)
    - Add to `app/services/conflict_resolution.py`
    - _Requirements: US-4 (4.1, 4.2)_
  
  - [ ]* 2.2 Write property test for confidence filtering
    - **Property 4: Low confidence memories are discarded**
    - **Validates: Requirements 4.1, 4.2**
    - Generate memories with confidence < 0.5 and verify they are marked for discard
    - Generate memories with confidence >= 0.5 and verify they are not discarded by this filter
  
  - [ ]* 2.3 Write unit tests for edge cases
    - Test confidence exactly 0.5 (should NOT be discarded)
    - Test confidence 0.0 and 1.0 boundaries

- [ ] 3. Implement DuplicateDetector component
  - [x] 3.1 Create DuplicateDetector class
    - Implement `find_duplicate(new_memory, existing_memories) -> Optional[StoredMemory]`
    - Match by type AND key equality
    - Return first matching StoredMemory or None
    - Add to `app/services/conflict_resolution.py`
    - _Requirements: US-2 (2.1, 2.2)_
  
  - [ ]* 3.2 Write property test for duplicate detection
    - **Property 2: Duplicate detection triggers update with correct target**
    - **Validates: Requirements 2.1, 2.2**
    - Generate memories with matching type+key and verify update action with correct target_memory_id
    - Generate memories with different type or key and verify no duplicate match
  
  - [ ]* 3.3 Write unit tests for duplicate detection edge cases
    - Test multiple duplicates (should return first match)
    - Test empty existing memories list
    - Test same key but different type (should not match)
    - Test same type but different key (should not match)

- [ ] 4. Extend LLMClient with contradiction and redundancy analysis
  - [x] 4.1 Create ContradictionAnalysisResponse and RedundancyAnalysisResponse models
    - Add ContradictionAnalysisResponse with has_contradiction, contradicting_id, reasoning fields
    - Add RedundancyAnalysisResponse with is_redundant, reasoning fields
    - Add to `app/models/conflict_resolution.py` (new file)
    - _Requirements: US-3 (3.1), US-5 (5.1)_
  
  - [x] 4.2 Implement analyze_contradiction method in LLMClient
    - Add method to `app/clients/llm_client.py`
    - Build prompt for contradiction detection
    - Parse JSON response into ContradictionAnalysisResponse
    - Include retry logic with exponential backoff
    - _Requirements: US-3 (3.1, 3.2)_
  
  - [x] 4.3 Implement analyze_redundancy method in LLMClient
    - Add method to `app/clients/llm_client.py`
    - Build prompt for redundancy detection
    - Parse JSON response into RedundancyAnalysisResponse
    - Include retry logic with exponential backoff
    - _Requirements: US-5 (5.1, 5.2)_
  
  - [ ]* 4.4 Write unit tests for LLM client extensions
    - Test contradiction detection with mocked LLM responses
    - Test redundancy detection with mocked LLM responses
    - Test error handling and retry logic
    - Test conservative fallback behavior

- [x] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement ContradictionDetector component
  - [x] 6.1 Create ContradictionDetector class
    - Implement `find_contradiction(new_memory, existing_memories) -> Optional[StoredMemory]`
    - Filter existing memories to same type only
    - Build prompt and call LLM client
    - Parse response and return contradicting memory if found
    - Add to `app/services/conflict_resolution.py`
    - _Requirements: US-3 (3.1, 3.2, 3.3)_
  
  - [ ]* 6.2 Write property test for contradiction detection
    - **Property 3: Contradiction triggers deactivate and insert**
    - **Validates: Requirements 3.2, 3.3, 3.4**
    - Use mocked LLM responses to simulate contradictions
    - Verify both deactivate (with target_memory_id) and insert actions are generated
    - Verify deactivate action targets the correct existing memory
  
  - [ ]* 6.3 Write unit tests for contradiction detection
    - Test with empty existing memories (should return None)
    - Test with different type memories (should not check them)
    - Test LLM failure fallback behavior

- [ ] 7. Implement RedundancyDetector component
  - [x] 7.1 Create RedundancyDetector class
    - Implement `is_redundant(new_memory, existing_memories) -> bool`
    - Build prompt and call LLM client
    - Parse response and return boolean
    - Implement conservative approach (default to False on uncertainty)
    - Add to `app/services/conflict_resolution.py`
    - _Requirements: US-5 (5.1, 5.2, 5.3)_
  
  - [ ]* 7.2 Write property test for redundancy detection
    - **Property 5: Redundant memories are discarded**
    - **Validates: Requirements 5.1, 5.2**
    - Use mocked LLM responses to simulate redundancy
    - Verify redundant memories get discard action
  
  - [ ]* 7.3 Write property test for unrelated memories
    - **Property 6: Unrelated memories are not merged**
    - **Validates: Requirements 5.3**
    - Use mocked LLM responses indicating no redundancy/contradiction
    - Verify unrelated memories are not marked as redundant or contradictory
  
  - [ ]* 7.4 Write unit tests for redundancy detection
    - Test with empty existing memories (should return False)
    - Test LLM failure fallback behavior (should return False - conservative)

- [ ] 8. Implement ConflictResolutionService orchestrator
  - [x] 8.1 Create ConflictResolutionService class
    - Initialize with LLM client and all detector components
    - Implement `resolve_conflicts(new_memories, existing_memories) -> ConflictResolutionResponse`
    - Implement sequential pipeline: confidence filter → duplicate → contradiction → redundancy → default insert
    - Handle contradiction case generating two actions (deactivate + insert)
    - Enforce maximum 3 actions limit
    - Add to `app/services/conflict_resolution.py`
    - _Requirements: US-1 (1.2), US-7 (7.3, 7.4)_
  
  - [ ]* 8.2 Write property test for processing all memories
    - **Property 1: All new memories are processed**
    - **Validates: Requirements 7.3**
    - Generate random lists of new memories
    - Verify each new memory results in at least one action (up to max 3)
  
  - [ ]* 8.3 Write property test for action limit
    - **Property 7: Action limit is enforced**
    - **Validates: Requirements 6.4**
    - Generate inputs that would produce more than 3 actions
    - Verify output contains at most 3 actions
  
  - [ ]* 8.4 Write unit tests for service orchestration
    - Test pipeline order (confidence filter runs first, then duplicate, etc.)
    - Test that once a memory is classified, it exits the pipeline
    - Test default to insert for memories that pass all filters
    - Test contradiction case generates exactly 2 actions

- [ ] 9. Create FastAPI endpoint
  - [x] 9.1 Add /resolve-conflicts POST endpoint
    - Add endpoint to `app/main.py`
    - Accept ConflictResolutionRequest
    - Return ConflictResolutionResponse
    - Initialize ConflictResolutionService on startup
    - Add error handling (422 for validation, 503 for LLM failures, 500 for unexpected)
    - Add logging for all requests and responses
    - _Requirements: US-6 (6.1, 6.2, 6.3), US-7 (7.1, 7.2)_
  
  - [ ]* 9.2 Write integration tests for endpoint
    - Test all 4 example scenarios from requirements (insert, update, contradiction, discard)
    - Test error responses (invalid input, LLM failure)
    - Test with mocked LLM client for deterministic results
  
  - [ ]* 9.3 Write unit tests for endpoint edge cases
    - Test empty new_memories list
    - Test empty existing_memories list
    - Test maximum actions limit enforcement

- [ ] 10. Final checkpoint and integration validation
  - [ ] 10.1 Run all property-based tests with 100+ iterations
    - Verify all 9 correctness properties pass
    - Check test coverage for all components
  
  - [ ] 10.2 Run integration tests with real LLM calls (optional, slow)
    - Test contradiction detection with real OpenAI API
    - Test redundancy detection with real OpenAI API
    - Verify conservative approach works as expected
  
  - [x] 10.3 Update main.py startup to initialize conflict resolution service
    - Add conflict_resolution_service global variable
    - Initialize in startup_event with llm_client
  
  - [x] 10.4 Final checkpoint
    - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with 100+ iterations
- Unit tests validate specific examples and edge cases
- LLM calls should be mocked in most tests for deterministic results
- Integration tests with real LLM calls should be marked as slow tests
- The conservative approach (prefer insert over discard) is implemented throughout
- Maximum 3 actions limit is enforced at the service level

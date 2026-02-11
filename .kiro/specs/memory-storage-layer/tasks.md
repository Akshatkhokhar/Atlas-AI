# Implementation Plan: Memory Storage Layer

## Overview

This implementation plan converts the memory storage layer design into actionable coding tasks. The system converts memory actions from Phase 2 (conflict resolution) into MongoDB database operation specifications. Each task builds incrementally, with property-based tests integrated throughout to validate correctness early.

## Tasks

- [ ] 1. Create storage layer models and types
  - Create `backend/app/models/storage.py` with OperationType enum, DatabaseOperation model, and StorageRequest/StorageResponse models
  - Define strict Pydantic models matching the design specifications
  - Add validation for max 3 operations per request
  - _Requirements: 1.1, 6.2, 6.3, 6.4_

- [ ]* 1.1 Write property test for storage models
  - **Property 7: Output Structure Validity**
  - **Validates: Requirements 6.1, 6.2, 6.3**
  - Test that any valid StorageResponse serializes to clean JSON with db_operations array

- [ ] 2. Implement core storage service
  - [ ] 2.1 Create `backend/app/services/memory_storage.py` with MemoryStorageService class
    - Implement `convert_actions_to_operations` method
    - Add action validation and operation mapping logic
    - _Requirements: 1.1, 1.2, 1.3_

  - [ ]* 2.2 Write property test for action to operation mapping
    - **Property 1: Action to Operation Type Mapping**
    - **Validates: Requirements 1.1, 1.2, 1.3**
    - Test that any valid action produces exactly one operation of correct type

  - [ ]* 2.3 Write property test for maximum operations limit
    - **Property 8: Maximum Operations Limit**
    - **Validates: Requirements 6.4**
    - Test that requests with >3 actions are rejected

- [ ] 3. Implement insert operation conversion
  - [ ] 3.1 Add `_convert_insert_action` method to MemoryStorageService
    - Build operation data with user_id, type, key, value, confidence, is_active=true
    - Include optional conversation_id and turn_id if provided
    - Set memory_id to null
    - _Requirements: 2.2, 2.4, 7.2, 7.3_

  - [ ]* 3.2 Write property test for insert operation data completeness
    - **Property 2: Insert Operation Data Completeness**
    - **Validates: Requirements 2.2, 2.4, 7.2**
    - Test that any insert action generates operation with all required fields and is_active=true

  - [ ]* 3.3 Write property test for context preservation
    - **Property 9: Context Preservation in Insert Operations**
    - **Validates: Requirements 7.3**
    - Test that conversation_id and turn_id appear in operation data when provided

- [ ] 4. Implement update operation conversion
  - [ ] 4.1 Add `_convert_update_action` method to MemoryStorageService
    - Build operation data with only value and confidence fields
    - Set memory_id from target_memory_id
    - Ensure is_active is NOT included
    - _Requirements: 3.2, 3.3, 3.5_

  - [ ]* 4.2 Write property test for update operation data contents
    - **Property 3: Update Operation Data Contents**
    - **Validates: Requirements 3.2, 3.5**
    - Test that any update action generates operation with only value and confidence, no is_active

  - [ ]* 4.3 Write property test for update memory ID preservation
    - **Property 4: Update Operation Preserves Memory ID**
    - **Validates: Requirements 3.3**
    - Test that update operation memory_id matches action target_memory_id

- [ ] 5. Implement deactivate operation conversion
  - [ ] 5.1 Add `_convert_deactivate_action` method to MemoryStorageService
    - Build operation data with only is_active=false
    - Set memory_id from target_memory_id
    - _Requirements: 4.1, 4.3_

  - [ ]* 5.2 Write property test for deactivate operation data contents
    - **Property 5: Deactivate Operation Data Contents**
    - **Validates: Requirements 4.1, 4.3**
    - Test that any deactivate action generates operation with only is_active=false field

- [ ] 6. Implement no-op operation conversion
  - [ ] 6.1 Add `_convert_discard_action` method to MemoryStorageService
    - Create operation with type no_op
    - Set memory_id to null
    - Set data to null
    - _Requirements: 5.1, 5.2_

  - [ ]* 6.2 Write property test for no-op operation
    - **Property 6: No-Op Operation Has Null Data**
    - **Validates: Requirements 5.2**
    - Test that any discard action generates no_op operation with null data

- [ ] 7. Add memory ID consistency validation
  - [ ] 7.1 Add validation helper to ensure memory_id null/non-null rules
    - Validate insert/no_op have memory_id=null
    - Validate update/deactivate have memory_id non-null
    - _Requirements: 6.5_

  - [ ]* 7.2 Write property test for memory ID consistency
    - **Property 10: Memory ID Null/Non-Null Consistency**
    - **Validates: Requirements 6.5**
    - Test that insert/no_op operations have null memory_id, update/deactivate have non-null

- [ ] 8. Create FastAPI endpoint
  - [ ] 8.1 Add `/store-memory` POST endpoint to `backend/app/main.py`
    - Accept StorageRequest
    - Call MemoryStorageService.convert_actions_to_operations
    - Return StorageResponse
    - Add error handling for validation errors
    - _Requirements: 1.1, 1.2, 1.3, 6.1, 6.2, 6.3, 6.4_

  - [ ]* 8.2 Write unit tests for endpoint
    - Test successful conversion with all action types
    - Test error handling for invalid inputs
    - Test max operations limit enforcement
    - _Requirements: 1.3, 6.4_

- [ ] 9. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 10. Add integration tests
  - [ ]* 10.1 Write integration test for end-to-end flow
    - Test complete flow from action request to JSON response
    - Test mixed action types in single request
    - Test context preservation across operations
    - _Requirements: 1.2, 7.3, 7.4_

- [ ] 11. Update service initialization
  - [ ] 11.1 Add MemoryStorageService to startup in `backend/app/main.py`
    - Initialize storage service on app startup
    - Add to global service instances
    - _Requirements: All_

- [ ] 12. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with minimum 100 iterations
- Unit tests validate specific examples and edge cases
- The storage layer does NOT execute database operations, only generates operation specifications
- Timestamps and memory ID generation are handled by a separate database executor (not in this spec)

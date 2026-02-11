"""
Test suite for Phase 3: Database Write Agent (Storage Service)
"""
from app.models.memory import Memory, MemoryType
from app.models.conflict_resolution import Action, ActionType
from app.models.storage import (
    DBOperation, DBOperationType, MemoryData, StorageResponse
)
from app.services.storage import StorageService


def test_insert_action():
    """Test converting INSERT action to database operation."""
    service = StorageService()
    
    memory = Memory(
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 11 AM",
        confidence=0.9
    )
    
    action = Action(
        action=ActionType.INSERT,
        memory=memory,
        target_memory_id=None
    )
    
    result = service.generate_operations(
        actions=[action],
        user_id="user_123"
    )
    
    assert len(result.db_operations) == 1
    op = result.db_operations[0]
    
    assert op.operation == DBOperationType.INSERT_MEMORY
    assert op.memory_id is None
    assert op.data is not None
    assert op.data.user_id == "user_123"
    assert op.data.type == "preference"
    assert op.data.key == "call_time"
    assert op.data.value == "after 11 AM"
    assert op.data.confidence == 0.9
    assert op.data.is_active is True
    
    print("✅ INSERT action conversion test passed")


def test_update_action():
    """Test converting UPDATE action to database operation."""
    service = StorageService()
    
    memory = Memory(
        type=MemoryType.PREFERENCE,
        key="call_time",
        value="after 2 PM",
        confidence=0.95
    )
    
    action = Action(
        action=ActionType.UPDATE,
        memory=memory,
        target_memory_id="mem_123"
    )
    
    result = service.generate_operations(
        actions=[action],
        user_id="user_456"
    )
    
    assert len(result.db_operations) == 1
    op = result.db_operations[0]
    
    assert op.operation == DBOperationType.UPDATE_MEMORY
    assert op.memory_id == "mem_123"
    assert op.data is not None
    assert op.data.user_id == "user_456"
    assert op.data.value == "after 2 PM"
    assert op.data.confidence == 0.95
    assert op.data.is_active is True
    
    print("✅ UPDATE action conversion test passed")


def test_deactivate_action():
    """Test converting DEACTIVATE action to database operation."""
    service = StorageService()
    
    memory = Memory(
        type=MemoryType.CONSTRAINT,
        key="weekend_work",
        value="I never work on weekends",
        confidence=0.85
    )
    
    action = Action(
        action=ActionType.DEACTIVATE,
        memory=memory,
        target_memory_id="mem_789"
    )
    
    result = service.generate_operations(
        actions=[action],
        user_id="user_789"
    )
    
    assert len(result.db_operations) == 1
    op = result.db_operations[0]
    
    assert op.operation == DBOperationType.DEACTIVATE_MEMORY
    assert op.memory_id == "mem_789"
    assert op.data is not None
    assert op.data.is_active is False
    
    print("✅ DEACTIVATE action conversion test passed")


def test_discard_action():
    """Test converting DISCARD action to NO_OP."""
    service = StorageService()
    
    memory = Memory(
        type=MemoryType.PREFERENCE,
        key="uncertain",
        value="maybe",
        confidence=0.3
    )
    
    action = Action(
        action=ActionType.DISCARD,
        memory=memory,
        target_memory_id=None
    )
    
    result = service.generate_operations(
        actions=[action],
        user_id="user_999"
    )
    
    assert len(result.db_operations) == 1
    op = result.db_operations[0]
    
    assert op.operation == DBOperationType.NO_OP
    assert op.memory_id is None
    assert op.data is None
    
    print("✅ DISCARD action conversion test passed")


def test_multiple_actions():
    """Test converting multiple actions (max 3)."""
    service = StorageService()
    
    actions = [
        Action(
            action=ActionType.INSERT,
            memory=Memory(
                type=MemoryType.PREFERENCE,
                key="key1",
                value="value1",
                confidence=0.9
            ),
            target_memory_id=None
        ),
        Action(
            action=ActionType.UPDATE,
            memory=Memory(
                type=MemoryType.FACT,
                key="key2",
                value="value2",
                confidence=0.85
            ),
            target_memory_id="mem_111"
        ),
        Action(
            action=ActionType.DISCARD,
            memory=Memory(
                type=MemoryType.COMMITMENT,
                key="key3",
                value="value3",
                confidence=0.4
            ),
            target_memory_id=None
        )
    ]
    
    result = service.generate_operations(
        actions=actions,
        user_id="user_multi"
    )
    
    assert len(result.db_operations) == 3
    assert result.db_operations[0].operation == DBOperationType.INSERT_MEMORY
    assert result.db_operations[1].operation == DBOperationType.UPDATE_MEMORY
    assert result.db_operations[2].operation == DBOperationType.NO_OP
    
    print("✅ Multiple actions conversion test passed")


def test_contradiction_scenario():
    """Test contradiction scenario (deactivate + insert)."""
    service = StorageService()
    
    actions = [
        Action(
            action=ActionType.DEACTIVATE,
            memory=Memory(
                type=MemoryType.CONSTRAINT,
                key="weekend_work_old",
                value="I never work on weekends",
                confidence=0.85
            ),
            target_memory_id="mem_old"
        ),
        Action(
            action=ActionType.INSERT,
            memory=Memory(
                type=MemoryType.CONSTRAINT,
                key="weekend_work_new",
                value="I work on weekends now",
                confidence=0.9
            ),
            target_memory_id=None
        )
    ]
    
    result = service.generate_operations(
        actions=actions,
        user_id="user_contradiction"
    )
    
    assert len(result.db_operations) == 2
    assert result.db_operations[0].operation == DBOperationType.DEACTIVATE_MEMORY
    assert result.db_operations[0].memory_id == "mem_old"
    assert result.db_operations[1].operation == DBOperationType.INSERT_MEMORY
    assert result.db_operations[1].memory_id is None
    
    print("✅ Contradiction scenario test passed")


def test_max_3_operations_enforced():
    """Test that maximum 3 operations are enforced."""
    service = StorageService()
    
    # Create 5 actions
    actions = [
        Action(
            action=ActionType.INSERT,
            memory=Memory(
                type=MemoryType.PREFERENCE,
                key=f"key{i}",
                value=f"value{i}",
                confidence=0.9
            ),
            target_memory_id=None
        )
        for i in range(5)
    ]
    
    result = service.generate_operations(
        actions=actions,
        user_id="user_max"
    )
    
    # Should only process first 3
    assert len(result.db_operations) == 3
    
    print("✅ Max 3 operations enforcement test passed")


def test_db_operation_validation():
    """Test DBOperation model validation rules."""
    
    # Valid INSERT operation
    op1 = DBOperation(
        operation=DBOperationType.INSERT_MEMORY,
        memory_id=None,
        data=MemoryData(
            user_id="user_123",
            type="preference",
            key="test_key",
            value="test value",
            confidence=0.9,
            is_active=True
        )
    )
    assert op1.operation == DBOperationType.INSERT_MEMORY
    
    # Valid NO_OP operation
    op2 = DBOperation(
        operation=DBOperationType.NO_OP,
        memory_id=None,
        data=None
    )
    assert op2.operation == DBOperationType.NO_OP
    
    # Valid UPDATE operation
    op3 = DBOperation(
        operation=DBOperationType.UPDATE_MEMORY,
        memory_id="mem_123",
        data=MemoryData(
            user_id="user_123",
            type="fact",
            key="test_key",
            value="test value",
            confidence=0.85,
            is_active=True
        )
    )
    assert op3.memory_id == "mem_123"
    
    print("✅ DBOperation validation test passed")


def test_memory_data_validation():
    """Test MemoryData model validation rules."""
    
    # Valid memory data
    data = MemoryData(
        user_id="user_123",
        type="preference",
        key="valid_key",
        value="valid value",
        confidence=0.9,
        is_active=True
    )
    assert data.user_id == "user_123"
    assert data.type == "preference"
    assert data.is_active is True
    
    # Test confidence bounds
    data2 = MemoryData(
        user_id="user_456",
        type="fact",
        key="another_key",
        value="another value",
        confidence=0.0,  # Min valid
        is_active=False
    )
    assert data2.confidence == 0.0
    
    data3 = MemoryData(
        user_id="user_789",
        type="constraint",
        key="third_key",
        value="third value",
        confidence=1.0,  # Max valid
        is_active=True
    )
    assert data3.confidence == 1.0
    
    print("✅ MemoryData validation test passed")


def run_all_tests():
    """Run all Phase 3 tests."""
    print("\n" + "="*60)
    print("PHASE 3: DATABASE WRITE AGENT TESTS")
    print("="*60 + "\n")
    
    test_insert_action()
    test_update_action()
    test_deactivate_action()
    test_discard_action()
    test_multiple_actions()
    test_contradiction_scenario()
    test_max_3_operations_enforced()
    test_db_operation_validation()
    test_memory_data_validation()
    
    print("\n" + "="*60)
    print("✅ ALL PHASE 3 TESTS PASSED!")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()

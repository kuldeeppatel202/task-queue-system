import pytest
from app.core.broker import RedisBroker
from app.core.config import settings

@pytest.fixture
def broker():
    """Create broker instance for testing"""
    broker = RedisBroker()
    yield broker
    # Cleanup
    broker.clear_queue(settings.DEFAULT_QUEUE)

def test_enqueue_task(broker):
    """Test enqueueing a task"""
    task_id = broker.enqueue(
        task_name="test_task",
        args=[1, 2],
        kwargs={"key": "value"}
    )
    
    assert task_id is not None
    assert len(task_id) > 0

def test_dequeue_task(broker):
    """Test dequeueing a task"""
    # Enqueue first
    task_id = broker.enqueue(
        task_name="test_task",
        args=[1, 2]
    )
    
    # Dequeue
    task_data = broker.dequeue([settings.DEFAULT_QUEUE], timeout=1)
    
    assert task_data is not None
    assert task_data["task_id"] == task_id
    assert task_data["task_name"] == "test_task"

def test_queue_length(broker):
    """Test getting queue length"""
    # Enqueue 3 tasks
    for i in range(3):
        broker.enqueue(task_name=f"task_{i}")
    
    length = broker.get_queue_length(settings.DEFAULT_QUEUE)
    assert length == 3

def test_clear_queue(broker):
    """Test clearing queue"""
    # Enqueue tasks
    broker.enqueue(task_name="task_1")
    broker.enqueue(task_name="task_2")
    
    # Clear
    broker.clear_queue(settings.DEFAULT_QUEUE)
    
    length = broker.get_queue_length(settings.DEFAULT_QUEUE)
    assert length == 0

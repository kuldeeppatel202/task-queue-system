import pytest
import time
from app.core.task import task, get_task, TASK_REGISTRY

# Define test task
@task(name="test_add")
def test_add(a: int, b: int) -> int:
    return a + b

@task(name="test_failing_task")
def test_failing_task():
    raise Exception("Test failure")

def test_task_registration():
    """Test that tasks are registered correctly"""
    assert "test_add" in TASK_REGISTRY
    assert callable(TASK_REGISTRY["test_add"])

def test_task_execution():
    """Test direct task execution"""
    result = test_add(5, 3)
    assert result == 8

def test_get_task():
    """Test retrieving task from registry"""
    task_func = get_task("test_add")
    assert callable(task_func)
    assert task_func(10, 5) == 15

def test_task_delay():
    """Test async task execution"""
    task_id = test_add.delay(2, 3)
    assert task_id is not None
    assert len(task_id) > 0

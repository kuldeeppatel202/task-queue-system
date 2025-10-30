import pytest
from fastapi.testclient import TestClient
from main import app
from app.tasks import example_tasks

client = TestClient(app)

def test_root():
    """Test root endpoint"""
    response = client.get("/api/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_submit_task():
    """Test task submission"""
    response = client.post(
        "/api/tasks/submit",
        json={
            "task_name": "add_numbers",
            "args": [5, 3],
            "kwargs": {}
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "pending"

def test_get_task_status():
    """Test getting task status"""
    # Submit task first
    submit_response = client.post(
        "/api/tasks/submit",
        json={
            "task_name": "add_numbers",
            "args": [10, 20]
        }
    )
    
    task_id = submit_response.json()["task_id"]
    
    # Get status
    status_response = client.get(f"/api/tasks/{task_id}")
    assert status_response.status_code == 200
    data = status_response.json()
    assert data["task_id"] == task_id

def test_list_tasks():
    """Test listing tasks"""
    response = client.get("/api/tasks?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "tasks" in data
    assert "count" in data

def test_queue_stats():
    """Test queue statistics"""
    response = client.get("/api/queues/stats")
    assert response.status_code == 200
    data = response.json()
    assert "queues" in data

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "redis" in data
    assert "database" in data


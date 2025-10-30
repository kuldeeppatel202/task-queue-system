from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from app.core.broker import broker
from app.db.database import get_db
from app.db.models import TaskResult, TaskStatus

router = APIRouter()

# Request/Response Models
class TaskSubmitRequest(BaseModel):
    task_name: str
    args: List = []
    kwargs: dict = {}
    queue: Optional[str] = None

class TaskSubmitResponse(BaseModel):
    task_id: str
    status: str
    message: str

class TaskStatusResponse(BaseModel):
    task_id: str
    task_name: str
    status: str
    result: Optional[dict] = None
    error_message: Optional[str] = None
    created_at: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    execution_time: Optional[float] = None
    retry_count: int = 0

class QueueStatsResponse(BaseModel):
    queue_name: str
    pending_tasks: int
    active_workers: int

@router.get("/")
def root():
    """API root endpoint"""
    return {
        "message": "Distributed Task Queue API",
        "version": "1.0.0",
        "endpoints": {
            "submit_task": "POST /api/tasks/submit",
            "get_status": "GET /api/tasks/{task_id}",
            "get_result": "GET /api/tasks/{task_id}/result",
            "list_tasks": "GET /api/tasks",
            "queue_stats": "GET /api/queues/stats"
        }
    }

@router.post("/tasks/submit", response_model=TaskSubmitResponse)
def submit_task(request: TaskSubmitRequest):
    """Submit a new task for execution"""
    try:
        # Import tasks to register them
        from app.tasks import example_tasks
        
        task_id = broker.enqueue(
            task_name=request.task_name,
            args=request.args,
            kwargs=request.kwargs,
            queue=request.queue
        )
        
        # Create database record
        with get_db() as db:
            task_result = TaskResult(
                task_id=task_id,
                task_name=request.task_name,
                queue_name=request.queue or "default",
                status=TaskStatus.PENDING,
                args=request.args,
                kwargs=request.kwargs
            )
            db.add(task_result)
        
        return TaskSubmitResponse(
            task_id=task_id,
            status="pending",
            message=f"Task {task_id} submitted successfully"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
def get_task_status(task_id: str):
    """Get task status and details"""
    with get_db() as db:
        task = db.query(TaskResult).filter(TaskResult.task_id == task_id).first()
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return TaskStatusResponse(
            task_id=task.task_id,
            task_name=task.task_name,
            status=task.status.value,
            result=task.result,
            error_message=task.error_message,
            created_at=task.created_at.isoformat() if task.created_at else None,
            started_at=task.started_at.isoformat() if task.started_at else None,
            completed_at=task.completed_at.isoformat() if task.completed_at else None,
            execution_time=task.execution_time,
            retry_count=task.retry_count
        )

@router.get("/tasks/{task_id}/result")
def get_task_result(task_id: str):
    """Get task result (waits for completion)"""
    with get_db() as db:
        task = db.query(TaskResult).filter(TaskResult.task_id == task_id).first()
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        if task.status == TaskStatus.SUCCESS:
            return {
                "task_id": task_id,
                "status": "success",
                "result": task.result
            }
        elif task.status == TaskStatus.FAILURE:
            return {
                "task_id": task_id,
                "status": "failure",
                "error": task.error_message
            }
        else:
            return {
                "task_id": task_id,
                "status": task.status.value,
                "message": "Task not yet completed"
            }

@router.get("/tasks")
def list_tasks(
    status: Optional[str] = Query(None),
    queue: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=1000)
):
    """List tasks with optional filters"""
    with get_db() as db:
        query = db.query(TaskResult)
        
        if status:
            try:
                status_enum = TaskStatus[status.upper()]
                query = query.filter(TaskResult.status == status_enum)
            except KeyError:
                raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        
        if queue:
            query = query.filter(TaskResult.queue_name == queue)
        
        tasks = query.order_by(TaskResult.created_at.desc()).limit(limit).all()
        
        return {
            "tasks": [task.to_dict() for task in tasks],
            "count": len(tasks)
        }

@router.get("/queues/stats")
def get_queue_stats():
    """Get statistics for all queues"""
    queues = broker.get_all_queues()
    
    stats = []
    for queue in queues:
        pending = broker.get_queue_length(queue)
        stats.append({
            "queue_name": queue,
            "pending_tasks": pending
        })
    
    return {"queues": stats}

@router.delete("/queues/{queue_name}")
def clear_queue(queue_name: str):
    """Clear all tasks from a queue (dangerous!)"""
    try:
        broker.clear_queue(queue_name)
        return {"message": f"Queue '{queue_name}' cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
def health_check():
    """Health check endpoint"""
    try:
        # Check Redis connection
        broker.client.ping()
        redis_status = "healthy"
    except:
        redis_status = "unhealthy"
    
    try:
        # Check database connection
        with get_db() as db:
            db.execute("SELECT 1")
        db_status = "healthy"
    except:
        db_status = "unhealthy"
    
    overall_status = "healthy" if redis_status == "healthy" and db_status == "healthy" else "unhealthy"
    
    return {
        "status": overall_status,
        "redis": redis_status,
        "database": db_status
    }


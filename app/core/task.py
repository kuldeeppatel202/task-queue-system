import functools
import traceback as tb
from typing import Callable, Any
from datetime import datetime
from app.core.broker import broker
from app.db.database import get_db
from app.db.models import TaskResult, TaskStatus
from app.core.config import settings

# Global task registry
TASK_REGISTRY = {}

def task(name: str = None, queue: str = None, max_retries: int = None):
    """Decorator to register a function as a task"""
    def decorator(func: Callable) -> Callable:
        # Use function name if task name not provided
        task_name = name or func.__name__
        
        # Store function in registry
        TASK_REGISTRY[task_name] = func
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            """Synchronous execution"""
            return func(*args, **kwargs)
        
        def delay(*args, **kwargs) -> str:
            """Execute task asynchronously"""
            # Create database entry
            task_id = broker.enqueue(
                task_name=task_name,
                args=list(args),
                kwargs=kwargs,
                queue=queue or settings.DEFAULT_QUEUE
            )
            
            # Create DB record
            with get_db() as db:
                task_result = TaskResult(
                    task_id=task_id,
                    task_name=task_name,
                    queue_name=queue or settings.DEFAULT_QUEUE,
                    status=TaskStatus.PENDING,
                    args=list(args),
                    kwargs=kwargs
                )
                db.add(task_result)
            
            return task_id
        
        def apply_async(args=None, kwargs=None, **options) -> str:
            """Advanced async execution with options"""
            task_id = broker.enqueue(
                task_name=task_name,
                args=args or [],
                kwargs=kwargs or {},
                queue=options.get('queue', queue or settings.DEFAULT_QUEUE),
                priority=options.get('priority', 0)
            )
            
            # Create DB record
            with get_db() as db:
                task_result = TaskResult(
                    task_id=task_id,
                    task_name=task_name,
                    queue_name=options.get('queue', queue or settings.DEFAULT_QUEUE),
                    status=TaskStatus.PENDING,
                    args=args or [],
                    kwargs=kwargs or {}
                )
                db.add(task_result)
            
            return task_id
        
        # Attach methods
        wrapper.delay = delay
        wrapper.apply_async = apply_async
        wrapper.task_name = task_name
        wrapper.is_task = True
        
        return wrapper
    
    return decorator

def get_task(task_name: str) -> Callable:
    """Retrieve task function from registry"""
    if task_name not in TASK_REGISTRY:
        raise ValueError(f"Task '{task_name}' not registered")
    return TASK_REGISTRY[task_name]

class TaskExecutor:
    """Handles task execution with error handling and retries"""
    
    @staticmethod
    def execute(task_data: dict) -> Any:
        """Execute a task with full lifecycle management"""
        task_id = task_data["task_id"]
        task_name = task_data["task_name"]
        args = task_data.get("args", [])
        kwargs = task_data.get("kwargs", {})
        
        start_time = datetime.utcnow()
        
        # Update database status
        with get_db() as db:
            db.query(TaskResult).filter(
                TaskResult.task_id == task_id
            ).update({
                "status": TaskStatus.STARTED,
                "started_at": start_time
            })
        
        try:
            # Get task function
            task_func = get_task(task_name)
            
            # Execute
            print(f"→ Executing {task_name} [{task_id}]")
            result = task_func(*args, **kwargs)
            
            # Calculate execution time
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()
            
            # Store success result
            with get_db() as db:
                db.query(TaskResult).filter(
                    TaskResult.task_id == task_id
                ).update({
                    "status": TaskStatus.SUCCESS,
                    "result": result,
                    "completed_at": end_time,
                    "execution_time": execution_time
                })
            
            print(f"✓ Task {task_id} completed in {execution_time:.2f}s")
            broker.update_task_status(task_id, "success")
            
            return result
            
        except Exception as e:
            # Handle failure
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()
            
            error_msg = str(e)
            traceback = tb.format_exc()
            
            print(f"✗ Task {task_id} failed: {error_msg}")
            
            # Check if should retry
            retry_count = task_data.get("retries", 0)
            max_retries = task_data.get("max_retries", settings.MAX_RETRIES)
            
            if retry_count < max_retries:
                # Requeue with incremented retry counter
                task_data["retries"] = retry_count + 1
                broker.enqueue(
                    task_name=task_name,
                    args=args,
                    kwargs=kwargs,
                    task_id=task_id,
                    queue=task_data.get("queue")
                )
                
                status = TaskStatus.RETRY
                print(f"↻ Retrying task {task_id} ({retry_count + 1}/{max_retries})")
            else:
                status = TaskStatus.FAILURE
            
            # Store failure
            with get_db() as db:
                db.query(TaskResult).filter(
                    TaskResult.task_id == task_id
                ).update({
                    "status": status,
                    "error_message": error_msg,
                    "traceback": traceback,
                    "completed_at": end_time,
                    "execution_time": execution_time,
                    "retry_count": retry_count + 1
                })
            
            broker.update_task_status(task_id, status.value)
            
            if status == TaskStatus.FAILURE:
                raise

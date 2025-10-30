import redis
import json
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.core.config import settings

class RedisBroker:
    """Handles all Redis queue operations"""
    
    def __init__(self):
        """Initialize Redis connection"""
        self.client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            socket_timeout=5,
            socket_connect_timeout=5,
            retry_on_timeout=True
        )
        
        # Verify connection
        try:
            self.client.ping()
            print("✓ Connected to Redis broker")
        except redis.ConnectionError as e:
            print(f"✗ Failed to connect to Redis: {e}")
            raise
    
    def enqueue(
        self,
        task_name: str,
        args: List = None,
        kwargs: Dict = None,
        queue: str = None,
        task_id: str = None,
        priority: int = 0
    ) -> str:
        """Add a task to queue"""
        args = args or []
        kwargs = kwargs or {}
        queue = queue or settings.DEFAULT_QUEUE
        task_id = task_id or str(uuid.uuid4())
        
        # Construct task message
        task_data = {
            "task_id": task_id,
            "task_name": task_name,
            "args": args,
            "kwargs": kwargs,
            "queue": queue,
            "priority": priority,
            "enqueued_at": datetime.utcnow().isoformat(),
            "retries": 0,
            "max_retries": settings.MAX_RETRIES
        }
        
        # Serialize to JSON
        message = json.dumps(task_data)
        
        # Add to queue
        queue_key = f"queue:{queue}"
        self.client.lpush(queue_key, message)
        
        # Store task metadata
        meta_key = f"task:meta:{task_id}"
        self.client.hset(meta_key, mapping=task_data)
        self.client.expire(meta_key, settings.RESULT_EXPIRES)
        
        # Publish event
        self.client.publish(
            "task:events",
            json.dumps({"task_id": task_id, "event": "enqueued"})
        )
        
        print(f"✓ Task {task_id} enqueued to {queue}")
        return task_id
    
    def dequeue(self, queues: List[str], timeout: int = 5) -> Optional[Dict]:
        """Blocking pop from multiple queues"""
        queue_keys = [f"queue:{q}" for q in queues]
        
        result = self.client.brpop(queue_keys, timeout=timeout)
        
        if result:
            queue_key, message = result
            task_data = json.loads(message)
            
            # Mark as started
            task_id = task_data["task_id"]
            self.update_task_status(task_id, "started")
            
            return task_data
        
        return None
    
    def update_task_status(self, task_id: str, status: str):
        """Update task status in metadata"""
        meta_key = f"task:meta:{task_id}"
        self.client.hset(meta_key, "status", status)
        
        # Publish status change
        self.client.publish(
            "task:events",
            json.dumps({"task_id": task_id, "event": status})
        )
    
    def get_task_status(self, task_id: str) -> Optional[str]:
        """Retrieve current task status"""
        meta_key = f"task:meta:{task_id}"
        return self.client.hget(meta_key, "status")
    
    def get_queue_length(self, queue: str = None) -> int:
        """Count pending tasks in queue"""
        queue = queue or settings.DEFAULT_QUEUE
        queue_key = f"queue:{queue}"
        return self.client.llen(queue_key)
    
    def clear_queue(self, queue: str = None):
        """Remove all tasks from queue"""
        queue = queue or settings.DEFAULT_QUEUE
        queue_key = f"queue:{queue}"
        self.client.delete(queue_key)
        print(f"✓ Cleared queue: {queue}")
    
    def get_all_queues(self) -> List[str]:
        """Get list of all queues"""
        keys = self.client.keys("queue:*")
        return [key.replace("queue:", "") for key in keys]

# Singleton instance
broker = RedisBroker()

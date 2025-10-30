from sqlalchemy import Column, String, Integer, DateTime, JSON, Float, Enum
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class TaskStatus(enum.Enum):
    """Enum for task states"""
    PENDING = "pending"
    STARTED = "started"
    SUCCESS = "success"
    FAILURE = "failure"
    RETRY = "retry"
    REVOKED = "revoked"

class TaskResult(Base):
    """Stores task execution results and metadata"""
    __tablename__ = "task_results"
    
    # Primary identifier
    task_id = Column(String(36), primary_key=True, index=True)
    
    # Task metadata
    task_name = Column(String(255), nullable=False, index=True)
    queue_name = Column(String(100), default="default", index=True)
    
    # Task state
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, index=True)
    
    # Task data
    args = Column(JSON, default=[])
    kwargs = Column(JSON, default={})
    result = Column(JSON, nullable=True)
    
    # Error handling
    error_message = Column(String, nullable=True)
    traceback = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Performance metrics
    execution_time = Column(Float, nullable=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "task_id": self.task_id,
            "task_name": self.task_name,
            "queue_name": self.queue_name,
            "status": self.status.value,
            "args": self.args,
            "kwargs": self.kwargs,
            "result": self.result,
            "error_message": self.error_message,
            "retry_count": self.retry_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "execution_time": self.execution_time
        }

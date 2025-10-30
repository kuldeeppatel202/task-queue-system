from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application configuration"""
    
    # API Settings
    APP_NAME: str = "Distributed Task Queue"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # Database Configuration
    DATABASE_URL: str = "postgresql://taskqueue_user:taskqueue_pass@taskqueue_postgres:5432/taskqueue_db"

    
    # Worker Settings
    WORKER_CONCURRENCY: int = 4
    WORKER_PREFETCH: int = 4
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 60
    
    # Queue Settings
    DEFAULT_QUEUE: str = "default"
    HIGH_PRIORITY_QUEUE: str = "high_priority"
    LOW_PRIORITY_QUEUE: str = "low_priority"
    
    # Task Settings
    TASK_TIMEOUT: int = 3600
    RESULT_EXPIRES: int = 86400
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

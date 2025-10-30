import sys
from app.core.worker import WorkerPool
from app.core.config import settings
from app.db.database import init_db

# Import tasks to register them
from app.tasks import example_tasks

def main():
    """Start worker pool"""
    print("=" * 60)
    print(f"Starting Worker Pool for {settings.APP_NAME}")
    print("=" * 60)
    
    # Initialize database
    init_db()
    
    # Parse command line arguments
    queues = [settings.DEFAULT_QUEUE]
    concurrency = settings.WORKER_CONCURRENCY
    
    if len(sys.argv) > 1:
        queues = sys.argv[1].split(",")
    
    if len(sys.argv) > 2:
        concurrency = int(sys.argv[2])
    
    print(f"Queues: {', '.join(queues)}")
    print(f"Concurrency: {concurrency}")
    print("=" * 60)
    
    # Create and start worker pool
    pool = WorkerPool(queues=queues, concurrency=concurrency)
    pool.start()
    pool.join()

if __name__ == "__main__":
    main()

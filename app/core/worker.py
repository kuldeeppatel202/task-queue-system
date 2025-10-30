import signal
import sys
import time
from multiprocessing import Process, cpu_count
from typing import List
from app.core.broker import broker
from app.core.task import TaskExecutor
from app.core.config import settings

class Worker:
    """Worker process that consumes tasks from queues"""
    
    def __init__(
        self,
        queues: List[str] = None,
        worker_id: int = 0
    ):
        """Initialize worker"""
        self.queues = queues or [settings.DEFAULT_QUEUE]
        self.worker_id = worker_id
        self.should_stop = False
        
        # Register signal handlers
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        signal.signal(signal.SIGINT, self._handle_shutdown)
        
        print(f"Worker-{worker_id} initialized")
        print(f"  Queues: {', '.join(self.queues)}")
    
    def _handle_shutdown(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\nWorker-{self.worker_id} received shutdown signal")
        self.should_stop = True
    
    def run(self):
        """Main worker loop"""
        print(f"✓ Worker-{self.worker_id} started, waiting for tasks...")
        
        while not self.should_stop:
            try:
                # Blocking pop with timeout
                task_data = broker.dequeue(self.queues, timeout=1)
                
                if task_data:
                    # Execute task
                    TaskExecutor.execute(task_data)
                
            except KeyboardInterrupt:
                print(f"\nWorker-{self.worker_id} interrupted")
                break
            except Exception as e:
                print(f"✗ Worker-{self.worker_id} error: {e}")
                time.sleep(1)
        
        print(f"✓ Worker-{self.worker_id} stopped gracefully")

class WorkerPool:
    """Manages multiple worker processes"""
    
    def __init__(
        self,
        queues: List[str] = None,
        concurrency: int = None
    ):
        self.queues = queues or [settings.DEFAULT_QUEUE]
        self.concurrency = concurrency or cpu_count()
        self.workers: List[Process] = []
    
    def start(self):
        """Spawn worker processes"""
        print(f"Starting worker pool with {self.concurrency} workers")
        
        for i in range(self.concurrency):
            worker = Worker(
                queues=self.queues,
                worker_id=i
            )
            
            process = Process(target=worker.run)
            process.start()
            self.workers.append(process)
        
        print(f"✓ Worker pool started with {len(self.workers)} workers")
    
    def stop(self):
        """Stop all worker processes"""
        print("Stopping worker pool...")
        
        for process in self.workers:
            process.terminate()
            process.join(timeout=10)
        
        print("✓ Worker pool stopped")
    
    def join(self):
        """Wait for all workers to finish"""
        try:
            for process in self.workers:
                process.join()
        except KeyboardInterrupt:
            self.stop()


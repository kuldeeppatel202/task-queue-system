import time
import random
from app.core.task import task

@task(name="add_numbers", queue="math")
def add_numbers(a: int, b: int) -> int:
    """Simple addition task"""
    print(f"Adding {a} + {b}")
    time.sleep(1)
    return a + b

@task(name="multiply_numbers", queue="math")
def multiply_numbers(a: int, b: int) -> int:
    """Simple multiplication task"""
    print(f"Multiplying {a} * {b}")
    time.sleep(1)
    return a * b

@task(name="send_email", queue="emails", max_retries=5)
def send_email(to: str, subject: str, body: str) -> dict:
    """Simulate sending an email"""
    print(f"Sending email to {to}: {subject}")
    time.sleep(2)
    
    # Simulate occasional failure
    if random.random() < 0.2:
        raise Exception("SMTP connection failed")
    
    return {
        "status": "sent",
        "to": to,
        "subject": subject,
        "sent_at": time.time()
    }

@task(name="process_image", queue="media")
def process_image(image_url: str, operations: list) -> dict:
    """Simulate image processing"""
    print(f"Processing image: {image_url}")
    time.sleep(5)
    
    return {
        "original": image_url,
        "processed": f"{image_url}_processed.jpg",
        "operations": operations,
        "size": "1920x1080"
    }

@task(name="generate_report", queue="reports")
def generate_report(user_id: int, report_type: str) -> dict:
    """Generate PDF report"""
    print(f"Generating {report_type} report for user {user_id}")
    time.sleep(10)
    
    return {
        "report_url": f"https://storage.example.com/reports/{user_id}_{report_type}.pdf",
        "pages": 15,
        "generated_at": time.time()
    }

@task(name="failing_task", queue="default")
def failing_task(should_fail: bool = True) -> str:
    """Task that always fails (for testing retries)"""
    if should_fail:
        raise Exception("This task is designed to fail")
    return "Success!"


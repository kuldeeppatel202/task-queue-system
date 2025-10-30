# ==========================
# Dockerfile for Task Queue App
# ==========================

# Use official lightweight Python image
FROM python:3.10-slim

# Set working directory inside container
WORKDIR /app

# Copy dependency file
COPY ../requirements.txt .

# Install system dependencies and Python packages
RUN apt-get update && apt-get install -y build-essential && \
    pip install --no-cache-dir -r requirements.txt && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY ../ ./

# Expose API port
EXPOSE 8000

# Default command (can be overridden in docker-compose)
CMD ["python", "main.py"]


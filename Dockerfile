FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for C-based python libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create input directory
RUN mkdir -p /input

# Default command (can be overridden in K8s)
ENTRYPOINT ["python", "-m", "app.main"]

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for data processing packages
# We use a single-stage build because multi-stage COPY with heavy ML 
# packages (numpy, scipy, sentence-transformers, torch) causes massive
# layer exports that hang Render/Heroku builds.
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev libpq5 && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install Python packages; no-cache-dir keeps image size down
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Unbuffered output for real-time logging
ENV PYTHONUNBUFFERED=1

ENV PORT=8000
EXPOSE $PORT

# Health check to ensure service is up
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.environ.get('PORT', '8000'); urllib.request.urlopen(f'http://localhost:{port}/health')" || exit 1

# Start the web server
CMD uvicorn api.main:app --host 0.0.0.0 --port $PORT --workers 1

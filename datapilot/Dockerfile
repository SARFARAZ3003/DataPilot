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

EXPOSE 10000

# Health check to ensure service is up
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:10000/health')" || exit 1

# Start the web server
# CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "10000", "--workers", "1"]
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

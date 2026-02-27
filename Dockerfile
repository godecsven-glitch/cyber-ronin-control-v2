# Cyber Ronin Control - Production Dockerfile
# Cloud Run compatible, minimal, secure

FROM python:3.12-slim-bookworm

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Set working directory
WORKDIR /app

# Install system dependencies (if needed for any packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files first (for layer caching)
COPY pyproject.toml .

# Install Python dependencies
# Use --no-cache-dir to keep image small
RUN pip install --no-cache-dir -e .

# Copy application code
COPY api/ ./api/
COPY core/ ./core/
COPY services/ ./services/
COPY agents/ ./agents/
COPY knowledge/ ./knowledge/
COPY system/ ./system/
COPY database/ ./database/
COPY backend/ ./backend/
COPY static/ ./static/
COPY templates/ ./templates/
COPY alembic/ ./alembic/
COPY alembic.ini ./alembic.ini

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

# Cloud Run expects port 8080
ENV PORT=8080
EXPOSE 8080

# Health check for Cloud Run
# Checks every 30s, timeout 5s, 3 failures = unhealthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# Run with uvicorn
# --host 0.0.0.0 required for Cloud Run
# --port from env (Cloud Run sets PORT=8080)
# --workers 1 (Cloud Run handles scaling via instances)
# --timeout-keep-alive 75 (Cloud Run's idle timeout is 300s)
CMD exec uvicorn api.main:app \
    --host 0.0.0.0 \
    --port ${PORT} \
    --workers 1 \
    --timeout-keep-alive 75 \
    --proxy-headers \
    --forwarded-allow-ips '*'

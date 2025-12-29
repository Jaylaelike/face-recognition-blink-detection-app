# Face Recognition System with Blink Detection
# Multi-stage build for optimized image size

FROM python:3.9-slim AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    libopenblas-dev \
    liblapack-dev \
    libx11-dev \
    libgtk-3-dev \
    libboost-python-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --default-timeout=100 --user -r requirements.txt

# Production stage
FROM python:3.9-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libopenblas0 \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application files only (no data)
COPY main.py .
COPY pocketbase_client.py .
COPY index.html .

# Copy audio files (greeting sounds)
COPY audio/ ./audio/

# Copy model file if exists (optional)
COPY yolov8m.pt* ./

# Create empty data directories (will be mounted as volumes in production)
RUN mkdir -p registered_faces uploaded_images uploaded_videos video_results data

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV POCKETBASE_URL=http://pocketbase:8090
ENV POCKETBASE_PUBLIC_URL=http://localhost:8080
ENV ENCODINGS_PATH=/app/data/face_encodings.pkl

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api || exit 1

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

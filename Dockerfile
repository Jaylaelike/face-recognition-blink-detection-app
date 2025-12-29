# Face Recognition System with Blink Detection
# Multi-stage build for optimized image size

FROM python:3.9-slim as builder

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
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.9-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libopenblas0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application files
COPY main.py .
COPY pocketbase_client.py .
COPY index.html .
COPY pb_collections_schema.json .

# Copy directories
COPY audio/ ./audio/
COPY registered_faces/ ./registered_faces/
COPY uploaded_images/ ./uploaded_images/
COPY uploaded_videos/ ./uploaded_videos/
COPY video_results/ ./video_results/

# Copy model files if they exist
COPY yolov8m.pt* ./
COPY face_encodings.pkl* ./

# Create directories if they don't exist
RUN mkdir -p registered_faces uploaded_images uploaded_videos video_results audio

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV POCKETBASE_URL=http://pocketbase:8080

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

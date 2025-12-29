# 🐳 Docker Setup Guide

## Quick Start

### 1. Start All Services
```bash
docker-compose up -d
```

This starts:
- **Face Recognition API** on `http://localhost:8000`
- **PocketBase Server** on `http://localhost:8080`

### 2. Initialize PocketBase Collections
```bash
# Wait for services to start, then run:
python init_pocketbase.py

# Or with Docker:
docker-compose exec face-recognition python init_pocketbase.py
```

### 3. Access the Application
- **Face Recognition UI**: http://localhost:8000
- **PocketBase Admin**: http://localhost:8080/_/

## Services

### Face Recognition API
- **Port**: 8000
- **Image**: Custom build from Dockerfile
- **Features**:
  - Real-time face recognition
  - Blink detection anti-spoofing
  - Audio greeting system
  - WebSocket support

### PocketBase Database
- **Port**: 8080
- **Image**: `ghcr.io/muchobien/pocketbase:latest`
- **Admin Credentials**:
  - Email: `admin@facerecognition.local`
  - Password: `admin123456`

## Docker Commands

### Start Services
```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d pocketbase
docker-compose up -d face-recognition

# Start with logs
docker-compose up
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes data)
docker-compose down -v
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f face-recognition
docker-compose logs -f pocketbase
```

### Rebuild
```bash
# Rebuild face-recognition image
docker-compose build face-recognition

# Rebuild and start
docker-compose up -d --build
```

### Shell Access
```bash
# Face Recognition container
docker-compose exec face-recognition bash

# PocketBase container
docker-compose exec pocketbase sh
```

## Configuration

### Environment Variables

#### Face Recognition API
| Variable | Default | Description |
|----------|---------|-------------|
| `POCKETBASE_URL` | `http://pocketbase:8080` | PocketBase server URL |
| `PYTHONUNBUFFERED` | `1` | Python output buffering |

#### PocketBase
| Variable | Default | Description |
|----------|---------|-------------|
| `POCKETBASE_ADMIN_EMAIL` | `admin@facerecognition.local` | Admin email |
| `POCKETBASE_ADMIN_PASSWORD` | `admin123456` | Admin password |

### Volumes

#### Face Recognition
```yaml
volumes:
  - ./registered_faces:/app/registered_faces    # Face images
  - ./uploaded_images:/app/uploaded_images      # Uploaded images
  - ./uploaded_videos:/app/uploaded_videos      # Uploaded videos
  - ./video_results:/app/video_results          # Processed videos
  - ./audio:/app/audio                          # Audio files
  - ./face_encodings.pkl:/app/face_encodings.pkl # Face encodings
```

#### PocketBase
```yaml
volumes:
  - pocketbase_data:/pb_data        # Database files
  - ./pb_migrations:/pb_migrations  # Migration scripts
```

## Network

All services are connected via `face-recognition-network` bridge network.

Internal hostnames:
- `face-recognition` → Face Recognition API
- `pocketbase` → PocketBase Server

## Health Checks

### Face Recognition API
```bash
curl http://localhost:8000/
```

### PocketBase
```bash
curl http://localhost:8080/api/health
```

## Production Deployment

### 1. Update Credentials
```yaml
# docker-compose.yml
environment:
  - POCKETBASE_ADMIN_EMAIL=your-secure-email@domain.com
  - POCKETBASE_ADMIN_PASSWORD=your-secure-password-here
```

### 2. Enable HTTPS (with Nginx)
Uncomment the nginx service in `docker-compose.yml` and create `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream face_api {
        server face-recognition:8000;
    }
    
    upstream pocketbase {
        server pocketbase:8080;
    }
    
    server {
        listen 80;
        server_name your-domain.com;
        
        location / {
            proxy_pass http://face_api;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
        }
        
        location /pb/ {
            proxy_pass http://pocketbase/;
            proxy_set_header Host $host;
        }
    }
}
```

### 3. Resource Limits
```yaml
# docker-compose.yml
services:
  face-recognition:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

### 4. Backup Strategy
```bash
# Backup PocketBase data
docker-compose exec pocketbase cp -r /pb_data /backup/

# Backup face encodings
cp face_encodings.pkl backup/

# Backup registered faces
tar -czf backup/registered_faces.tar.gz registered_faces/
```

## Troubleshooting

### PocketBase Connection Error
```
Error: Connection refused to pocketbase:8080
```
**Solution**: Wait for PocketBase to be healthy
```bash
docker-compose ps  # Check status
docker-compose logs pocketbase  # Check logs
```

### Face Recognition Build Fails
```
Error: Could not build wheels for dlib
```
**Solution**: Ensure sufficient memory for build
```bash
# Increase Docker memory limit to 4GB+
docker-compose build --no-cache face-recognition
```

### Collections Not Found
```
Error: Collection 'face_users' not found
```
**Solution**: Run initialization script
```bash
python init_pocketbase.py
```

### WebSocket Connection Failed
```
Error: WebSocket connection to 'ws://localhost:8000/ws/realtime-scan' failed
```
**Solution**: Check if face-recognition container is running
```bash
docker-compose ps
docker-compose restart face-recognition
```

## File Structure

```
project/
├── docker-compose.yml          # Docker Compose configuration
├── Dockerfile                  # Face Recognition image
├── init_pocketbase.py          # PocketBase initialization
├── pb_migrations/              # PocketBase migrations
│   └── 1_init_collections.js
├── main.py                     # FastAPI application
├── pocketbase_client.py        # PocketBase client
├── index.html                  # Web UI
├── requirements.txt            # Python dependencies
├── audio/                      # Audio files
├── registered_faces/           # Face images
├── uploaded_images/            # Uploaded images
├── uploaded_videos/            # Uploaded videos
└── video_results/              # Processed videos
```

## Quick Reference

| Action | Command |
|--------|---------|
| Start all | `docker-compose up -d` |
| Stop all | `docker-compose down` |
| View logs | `docker-compose logs -f` |
| Rebuild | `docker-compose up -d --build` |
| Init PocketBase | `python init_pocketbase.py` |
| Shell access | `docker-compose exec face-recognition bash` |
| Check status | `docker-compose ps` |

## Support

- **Face Recognition API**: http://localhost:8000/docs
- **PocketBase Admin**: http://localhost:8080/_/
- **PocketBase Docs**: https://pocketbase.io/docs/

---

**Status**: ✅ Ready for Docker deployment
**Last Updated**: December 2024

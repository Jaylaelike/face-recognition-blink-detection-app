# Face Recognition System - Setup Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Webcam/Camera
- pip package manager

### Installation Steps

#### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Install Additional System Libraries (Linux/macOS)
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y python3-dev cmake libopenblas-dev liblapack-dev

# macOS
brew install cmake
```

#### 3. Download YOLO Face Detection Model
```bash
# The model will auto-download on first run, or download manually:
# Option 1: Use YOLOv8n (lightweight)
# The ultralytics library will auto-download the base model

# Option 2: Use a pre-trained face detection model
# Download from: https://github.com/derronqi/yolov8-face
```

#### 4. Run the Backend API
```bash
python main.py
```

The API will start on `http://localhost:8000`

#### 5. Open the Frontend
Open `index.html` in your web browser, or serve it using:
```bash
python -m http.server 3000
```

Then visit `http://localhost:3000`

---

## 📁 Project Structure

```
face-recognition-system/
├── main.py                  # FastAPI backend
├── index.html              # Frontend web app
├── requirements.txt        # Python dependencies
├── face_encodings.pkl      # Stored face encodings (auto-generated)
├── registered_faces/       # Stored face images (auto-generated)
│   ├── user1/
│   │   └── 0.jpg
│   └── user2/
│       └── 0.jpg
└── yolov8n-face.pt        # YOLO model (auto-downloaded)
```

---

## 🎯 Features

### User Registration
- Capture face via webcam
- Enter username
- System extracts and stores face encoding
- Multiple faces per user supported

### Face Recognition
- Real-time face detection
- Compare against registered faces
- Display username and confidence score

### Admin Panel
- View all registered users
- Delete users
- Retrain model with all faces
- View statistics

---

## 🔧 API Endpoints

### POST `/register`
Register a new face with username
- Body: `multipart/form-data`
  - `username`: string
  - `image`: file

### POST `/recognize`
Recognize a face from image
- Body: `multipart/form-data`
  - `image`: file

### GET `/users`
Get all registered users

### DELETE `/user/{username}`
Delete a specific user

### POST `/retrain`
Retrain the model with all registered faces

---

## ⚙️ Configuration

### Change API URL
Edit `index.html` and update:
```javascript
const API_URL = 'http://your-server:8000';
```

### Adjust Recognition Tolerance
Edit `main.py` in the `recognize_face` function:
```python
matches = face_recognition.compare_faces(
    data["encodings"], 
    face_encoding, 
    tolerance=0.6  # Lower = stricter (default: 0.6)
)
```

### Change Video Resolution
Edit `index.html`:
```javascript
video: { width: 1280, height: 720 }  // Increase for better quality
```

---

## 🐛 Troubleshooting

### Camera Not Working
- Check browser permissions
- Try a different browser (Chrome recommended)
- Ensure HTTPS or localhost

### "No face detected" Error
- Ensure good lighting
- Face camera directly
- Move closer to camera

### Import Errors
```bash
# Reinstall face_recognition dependencies
pip install cmake
pip install dlib
pip install face-recognition
```

### CORS Errors
- Ensure API is running
- Check API_URL in frontend
- Verify CORS middleware in FastAPI

---

## 🔒 Security Considerations

### Production Deployment
1. Add authentication/authorization
2. Use HTTPS
3. Implement rate limiting
4. Validate file uploads
5. Add database for persistence
6. Implement user permissions

### Recommended Security Additions
```python
# Add to FastAPI
from fastapi import Security, Depends
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/register")
async def register_face(
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    # Verify token
    pass
```

---

## 🚀 Advanced Features

### Add Database Support
Replace pickle with PostgreSQL/MongoDB:
```python
from sqlalchemy import create_engine
from databases import Database

DATABASE_URL = "postgresql://user:pass@localhost/facedb"
database = Database(DATABASE_URL)
```

### Add Real-time Video Recognition
Implement WebSocket support for live video streaming:
```python
from fastapi import WebSocket

@app.websocket("/ws/recognize")
async def websocket_recognize(websocket: WebSocket):
    await websocket.accept()
    # Handle video frames
```

### Deploy with Docker
Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 📊 Performance Optimization

1. Use GPU acceleration for YOLO
2. Implement face encoding caching
3. Add Redis for session management
4. Use async face recognition processing
5. Implement batch processing for multiple faces

---

## 📝 License & Credits

- **YOLOv8**: Ultralytics (AGPL-3.0)
- **face_recognition**: Adam Geitgey (MIT)
- **FastAPI**: Sebastián Ramírez (MIT)

---

## 🤝 Contributing

Feel free to submit issues and enhancement requests!
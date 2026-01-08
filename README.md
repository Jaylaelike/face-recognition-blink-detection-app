# Face Recognition & Blink Detection App

A real-time face recognition system with advanced blink detection capabilities, built with Python, OpenCV, and FastAPI. The application features audio greetings, PocketBase integration for data persistence, and Docker support for easy deployment.

![Application Screenshot](https://56fwnhyzti.ufs.sh/f/aK4w8mNL3AiPrIjvnaxDpClbcFthovBKOUd8xfkwTzNX6YSa)

## 🌟 Features

- **Real-time Face Recognition**: Identify and recognize faces in live video streams
- **Blink Detection**: Advanced eye aspect ratio (EAR) algorithm for accurate blink detection
- **Audio Greetings**: Personalized audio greetings when faces are recognized
- **PocketBase Integration**: Store and manage user data with PocketBase backend
- **Web Interface**: Clean, responsive HTML interface for video streaming
- **Docker Support**: Containerized deployment with Docker and Docker Compose
- **Optimized Performance**: Efficient processing with configurable frame skipping and detection intervals

## 🏗️ System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           🖥️  CLIENT BROWSER                                │
│  ┌─────────────────┐    ┌─────────────────┐                                │
│  │   📷 Webcam     │───▶│  Web Interface  │                                │
│  └─────────────────┘    │  (index.html)   │                                │
│                         └────────┬────────┘                                │
└──────────────────────────────────│─────────────────────────────────────────┘
                                   │ HTTP/WebSocket
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        🐳  DOCKER ENVIRONMENT                               │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     Nginx Reverse Proxy (:80)                        │   │
│  └──────────────┬─────────────────────────────────────┬────────────────┘   │
│                 │ /api                                │ /                   │
│                 ▼                                     ▼                     │
│  ┌──────────────────────────────────┐   ┌──────────────────────────────┐   │
│  │   Face Recognition API (:8000)   │   │  Frontend Container (:3000)  │   │
│  │  ┌────────────────────────────┐  │   │  ┌────────────────────────┐  │   │
│  │  │     ⚡ FastAPI Server      │  │   │  │  Static File Server    │  │   │
│  │  └─────────────┬──────────────┘  │   │  └────────────────────────┘  │   │
│  │                ▼                  │   └──────────────────────────────┘   │
│  │  ┌────────────────────────────┐  │                                       │
│  │  │       📹 OpenCV            │  │                                       │
│  │  └─────────────┬──────────────┘  │                                       │
│  │                ▼                  │                                       │
│  │  ┌────────────────────────────┐  │   ┌──────────────────────────────┐   │
│  │  │   🎭 face_recognition      │◀─┼──▶│    PocketBase (:8090)        │   │
│  │  └─────────────┬──────────────┘  │   │  ┌────────────────────────┐  │   │
│  │                ▼                  │   │  │   👥 Users Collection  │  │   │
│  │  ┌────────────────────────────┐  │   │  ├────────────────────────┤  │   │
│  │  │    👁️ Blink Detection      │  │   │  │   📋 Activity Logs     │  │   │
│  │  └─────────────┬──────────────┘  │   │  └────────────────────────┘  │   │
│  │                ▼                  │   └──────────────────────────────┘   │
│  │  ┌────────────────────────────┐  │                                       │
│  │  │   🔊 Audio Greetings       │  │                                       │
│  │  └────────────────────────────┘  │                                       │
│  └──────────────────────────────────┘                                       │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
  👤 User                 🌐 Browser              ⚡ FastAPI             �️ PocketBase
     │                        │                       │                       │
     │   Access Web Page      │                       │                       │
     │───────────────────────▶│                       │                       │
     │                        │   Connect WebSocket   │                       │
     │                        │──────────────────────▶│                       │
     │                        │                       │                       │
     │                        │      ┌────────────────┴───────────────┐       │
     │                        │      │     VIDEO PROCESSING LOOP      │       │
     │                        │      └────────────────┬───────────────┘       │
     │                        │                       │                       │
     │                        │   Send Video Frame    │                       │
     │                        │──────────────────────▶│                       │
     │                        │                       │                       │
     │                        │                       │──▶ Process Frame      │
     │                        │                       │──▶ Detect Faces       │
     │                        │                       │──▶ Match Encodings    │
     │                        │                       │──▶ Calculate EAR      │
     │                        │                       │                       │
     │                        │                       │   [If Face Matched]   │
     │                        │                       │──────────────────────▶│
     │                        │                       │   Log Recognition     │
     │                        │   🔊 Play Greeting    │                       │
     │                        │◀──────────────────────│                       │
     │                        │                       │                       │
     │                        │   Annotated Frame     │                       │
     │                        │◀──────────────────────│                       │
     │   Display Results      │                       │                       │
     │◀───────────────────────│                       │                       │
     │                        │                       │                       │
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SYSTEM LAYERS                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  📥 INPUT LAYER                                                             │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐                   │
│  │  Webcam Feed  │  │ Image Upload  │  │ Video Upload  │                   │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘                   │
│          │                  │                  │                            │
│          └──────────────────┼──────────────────┘                            │
│                             ▼                                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ⚙️ PROCESSING LAYER                                                        │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │                                                                       │ │
│  │  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐               │ │
│  │  │   YOLOv8    │───▶│    dlib     │───▶│    Face     │               │ │
│  │  │   (Face     │    │  (Facial    │    │  Encoding   │               │ │
│  │  │  Detection) │    │  Landmarks) │    │ (128-d vec) │               │ │
│  │  └─────────────┘    └──────┬──────┘    └──────┬──────┘               │ │
│  │                            │                  │                       │ │
│  │                            ▼                  │                       │ │
│  │                     ┌─────────────┐           │                       │ │
│  │                     │     EAR     │           │                       │ │
│  │                     │  Algorithm  │           │                       │ │
│  │                     │   (Blink)   │           │                       │ │
│  │                     └─────────────┘           │                       │ │
│  │                                               │                       │ │
│  └───────────────────────────────────────────────┼───────────────────────┘ │
│                                                  │                          │
├──────────────────────────────────────────────────┼──────────────────────────┤
│                                                  ▼                          │
│  💾 STORAGE LAYER                                                           │
│  ┌───────────────────┐  ┌───────────────────┐  ┌───────────────────┐       │
│  │ face_encodings.pkl│  │ registered_faces/ │  │   PocketBase DB   │       │
│  │   (Known Faces)   │  │   (Face Images)   │  │  (User Profiles)  │       │
│  └───────────────────┘  └───────────────────┘  └───────────────────┘       │
│                                                                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  📤 OUTPUT LAYER                                                            │
│  ┌───────────────────┐  ┌───────────────────┐  ┌───────────────────┐       │
│  │   Video Stream    │  │  Audio Greeting   │  │   JSON Response   │       │
│  │  (Annotated)      │  │  (Personalized)   │  │   (API Data)      │       │
│  └───────────────────┘  └───────────────────┘  └───────────────────┘       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- Python 3.8+
- Docker and Docker Compose (for containerized deployment)
- Webcam or video input device
- PocketBase instance (included in Docker setup)

## 🚀 Quick Start

### Option 1: Docker Deployment (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/Jaylaelike/face-recognition-blink-detection-app.git
   cd face-recognition-blink-detection-app
   ```

2. **Start the application with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Web Interface: http://localhost:8080
   - PocketBase Admin: http://localhost:8090/_/

### Option 2: Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/Jaylaelike/face-recognition-blink-detection-app.git
   cd face-recognition-blink-detection-app
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PocketBase**
   ```bash
   python setup_pocketbase_collections.py
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Open your browser**
   - Navigate to http://localhost:8000

## 📁 Project Structure

```
face-recognition-blink-detection-app/
├── main.py                              # Main FastAPI application
├── pocketbase_client.py                 # PocketBase client integration
├── index.html                           # Web interface
├── requirements.txt                     # Python dependencies
├── Dockerfile                           # Docker container configuration
├── docker-compose.yml                   # Docker Compose orchestration
├── nginx.conf                           # Nginx reverse proxy configuration
├── audio/                               # Audio greeting files
├── setup_pocketbase_collections.py      # PocketBase schema setup
├── check_pocketbase_setup.py           # Verify PocketBase configuration
├── test_audio_greeting.py              # Audio greeting test script
├── pb_collections_schema.json          # PocketBase collection schema
├── DOCUMENT.md                         # Main documentation
├── INSTALL-SETUP.md                    # Installation guide
├── DOCKER_SETUP.md                     # Docker setup guide
├── POCKETBASE_SETUP.md                 # PocketBase configuration
├── BLINK_DETECTION_SUMMARY.md          # Blink detection details
├── AUDIO_GREETING_README.md            # Audio greeting system
├── OPTIMIZATION_GUIDE.md               # Performance optimization
└── GREETING_BEHAVIOR_SUMMARY.md        # Greeting behavior logic
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
POCKETBASE_URL=http://localhost:8090
POCKETBASE_ADMIN_EMAIL=admin@example.com
POCKETBASE_ADMIN_PASSWORD=your_secure_password
```

### Blink Detection Parameters

Adjust in `main.py`:

```python
EYE_AR_THRESH = 0.25          # Eye aspect ratio threshold
EYE_AR_CONSEC_FRAMES = 3      # Consecutive frames for blink
FRAME_SKIP = 2                # Process every nth frame
```

### Audio Greetings

Place audio files in the `audio/` directory:
- Supported formats: MP3, WAV
- Naming convention: `{person_name}_greeting.mp3`

## 📖 Documentation

Comprehensive documentation is available in the repository:

- **[DOCUMENT.md](DOCUMENT.md)** - Complete system documentation
- **[INSTALL-SETUP.md](INSTALL-SETUP.md)** - Detailed installation instructions
- **[DOCKER_SETUP.md](DOCKER_SETUP.md)** - Docker deployment guide
- **[POCKETBASE_SETUP.md](POCKETBASE_SETUP.md)** - PocketBase configuration
- **[BLINK_DETECTION_OPTIMIZED.md](BLINK_DETECTION_OPTIMIZED.md)** - Blink detection algorithm
- **[AUDIO_GREETING_SETUP.md](AUDIO_GREETING_SETUP.md)** - Audio system setup
- **[OPTIMIZATION_GUIDE.md](OPTIMIZATION_GUIDE.md)** - Performance tuning
- **[GREETING_OPTIMIZATION.md](GREETING_OPTIMIZATION.md)** - Greeting behavior optimization

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **Computer Vision**: OpenCV, dlib, face_recognition
- **Database**: PocketBase
- **Audio**: pygame
- **Web Server**: Nginx (in Docker deployment)
- **Containerization**: Docker, Docker Compose

## 🎯 Key Features Explained

### Face Recognition
The application uses the `face_recognition` library built on dlib's state-of-the-art face recognition built with deep learning. It can:
- Detect multiple faces in real-time
- Compare and match faces against known encodings
- Handle varying lighting conditions and angles

### Blink Detection
Implements the Eye Aspect Ratio (EAR) algorithm to detect blinks:
- Calculates the ratio between eye landmark distances
- Tracks consecutive frames below threshold
- Prevents false positives with frame skipping

### Audio Greetings
Personalized audio playback system:
- Plays greeting when a face is first recognized
- Cooldown period to prevent repeated greetings
- Supports multiple users with unique audio files

### PocketBase Integration
Lightweight backend for data persistence:
- User profile management
- Face encoding storage
- Activity logging
- Admin interface for data management

## 🔍 Troubleshooting

### Camera Not Working
```bash
# Check camera access
ls -l /dev/video*

# Test camera
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

### PocketBase Connection Issues
```bash
# Verify PocketBase is running
curl http://localhost:8090/api/health

# Check collections setup
python check_pocketbase_setup.py
```

### Audio Not Playing
- Ensure audio files are in the correct directory
- Check pygame installation: `pip install pygame`
- Verify audio file format compatibility

### Docker Issues
```bash
# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Rebuild containers
docker-compose up -d --build
```

## 📊 Performance Optimization

The application includes several optimization techniques:

1. **Frame Skipping**: Process every nth frame to reduce CPU usage
2. **Face Detection Interval**: Adjust detection frequency
3. **Resolution Scaling**: Reduce frame size for faster processing
4. **Greeting Cooldown**: Prevent excessive audio playback

See [OPTIMIZATION_GUIDE.md](OPTIMIZATION_GUIDE.md) for detailed tuning instructions.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 👤 Author

**Jaylaelike**

- GitHub: [@Jaylaelike](https://github.com/Jaylaelike)
- Repository: [face-recognition-blink-detection-app](https://github.com/Jaylaelike/face-recognition-blink-detection-app)

## 🙏 Acknowledgments

- [face_recognition](https://github.com/ageitgey/face_recognition) library by Adam Geitgey
- [dlib](http://dlib.net/) by Davis King
- [OpenCV](https://opencv.org/) community
- [PocketBase](https://pocketbase.io/) team
- [FastAPI](https://fastapi.tiangolo.com/) framework

## 📮 Support

If you encounter any issues or have questions:

1. Check the [documentation](DOCUMENT.md)
2. Search [existing issues](https://github.com/Jaylaelike/face-recognition-blink-detection-app/issues)
3. Open a [new issue](https://github.com/Jaylaelike/face-recognition-blink-detection-app/issues/new)

## 🗺️ Roadmap

- [ ] Multi-camera support
- [ ] Machine learning model training interface
- [ ] Mobile app integration
- [ ] Cloud deployment guide
- [ ] Advanced analytics dashboard
- [ ] REST API documentation
- [ ] Unit test coverage
- [ ] CI/CD pipeline

---

⭐ If you find this project useful, please consider giving it a star on GitHub!
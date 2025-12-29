import asyncio
import base64
import json
import os
import pickle
import shutil
import tempfile
import time
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import cv2
import face_recognition
import numpy as np
from fastapi import (
    FastAPI,
    File,
    Form,
    HTTPException,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from ultralytics import YOLO

# Import PocketBase client
from pocketbase_client import db as pocketbase_db

app = FastAPI(title="Optimized Face Recognition System")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for audio
if os.path.exists("audio"):
    app.mount("/audio", StaticFiles(directory="audio"), name="audio")

# Paths
MODEL_PATH = "yolov8m.pt"
ENCODINGS_PATH = os.environ.get("ENCODINGS_PATH", "face_encodings.pkl")
FACES_DIR = "registered_faces"
VIDEOS_DIR = "uploaded_videos"
RESULTS_DIR = "video_results"
IMAGES_DIR = "uploaded_images"

# Create directories
Path(FACES_DIR).mkdir(exist_ok=True)
Path(VIDEOS_DIR).mkdir(exist_ok=True)
Path(RESULTS_DIR).mkdir(exist_ok=True)
Path(IMAGES_DIR).mkdir(exist_ok=True)

# Load YOLO model (optional)
try:
    yolo_model = YOLO(MODEL_PATH)
    print(f"✅ Loaded YOLO model: {MODEL_PATH}")
except Exception as e:
    print(f"⚠️ YOLO model error: {e}")
    yolo_model = None

# Optimizations
FRAME_SCALE = 0.5  # Downscale frames to 50% for faster processing
REALTIME_FRAME_SKIP = 2  # Process every 2nd frame for realtime
VIDEO_FRAME_SKIP = 5  # Process every 5th frame for video analysis
FACE_DETECTION_MODEL = "hog"  # Use HOG instead of CNN for speed
RECOGNITION_TOLERANCE = 0.6

# Cache for face encodings
face_encodings_cache = {"encodings": [], "names": [], "last_updated": 0}

# Blink detection state - tracks blink history per face
# Key: face identifier (position-based), Value: {"blinks": [], "last_ear": 0.0}
blink_tracking = {}

# Optimized blink detection parameters
EAR_THRESHOLD = 0.21  # Eye Aspect Ratio threshold (lowered for better sensitivity)
                      # Normal open eyes: 0.25-0.4, Closed: <0.2
                      # 0.21 provides good balance between false positives and detection
BLINK_CONSECUTIVE_FRAMES = 1  # Reduced to 1 for faster blink detection
                               # Natural blinks are 100-400ms, we process every 400ms
LIVENESS_TIME_WINDOW = 5.0  # Increased to 5 seconds for more reliable detection
                            # Humans blink 15-20 times/min (every 3-4 seconds)
                            # 5 seconds gives high confidence while staying responsive
MIN_BLINKS_FOR_LIVENESS = 1  # Minimum blinks required to confirm liveness


def calculate_eye_aspect_ratio(eye_landmarks):
    """
    Calculate Eye Aspect Ratio (EAR) for blink detection.
    
    EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
    where p1-p6 are the 6 eye landmarks in order:
    p1, p4: left and right corners
    p2, p3: top landmarks
    p5, p6: bottom landmarks
    
    Args:
        eye_landmarks: List of 6 (x, y) tuples representing eye landmarks
    
    Returns:
        float: Eye Aspect Ratio (typically 0.2-0.4, <0.25 indicates closed eye)
    """
    # Compute distances
    p1, p2, p3, p4, p5, p6 = eye_landmarks
    
    # Vertical distances
    vertical1 = np.linalg.norm(np.array(p2) - np.array(p6))
    vertical2 = np.linalg.norm(np.array(p3) - np.array(p5))
    
    # Horizontal distance
    horizontal = np.linalg.norm(np.array(p1) - np.array(p4))
    
    # EAR formula
    if horizontal == 0:
        return 0.0
    
    ear = (vertical1 + vertical2) / (2.0 * horizontal)
    return ear


def detect_blink_from_landmarks(face_landmarks_dict):
    """
    Detect if eyes are closed based on facial landmarks.
    Optimized for performance and accuracy.
    
    Args:
        face_landmarks_dict: Dictionary with 'left_eye' and 'right_eye' landmark lists
    
    Returns:
        tuple: (is_blinking: bool, avg_ear: float)
    """
    try:
        left_eye = face_landmarks_dict.get('left_eye', [])
        right_eye = face_landmarks_dict.get('right_eye', [])
        
        if len(left_eye) < 6 or len(right_eye) < 6:
            return False, 0.0
        
        # Calculate EAR for both eyes
        left_ear = calculate_eye_aspect_ratio(left_eye)
        right_ear = calculate_eye_aspect_ratio(right_eye)
        
        # Average EAR (more stable than individual eyes)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Eyes are closed if EAR is below threshold
        # Using average reduces false positives from winks or partial occlusions
        is_blinking = avg_ear < EAR_THRESHOLD
        
        return is_blinking, avg_ear
    except Exception as e:
        # Fail silently to avoid disrupting face recognition
        return False, 0.0


# Load face encodings with caching
def load_encodings():
    global face_encodings_cache
    current_mtime = (
        os.path.getmtime(ENCODINGS_PATH) if os.path.exists(ENCODINGS_PATH) else 0
    )

    if current_mtime > face_encodings_cache["last_updated"]:
        if os.path.exists(ENCODINGS_PATH):
            with open(ENCODINGS_PATH, "rb") as f:
                data = pickle.load(f)
                face_encodings_cache = {
                    "encodings": data["encodings"],
                    "names": data["names"],
                    "last_updated": current_mtime,
                }
        else:
            face_encodings_cache = {"encodings": [], "names": [], "last_updated": 0}

    return face_encodings_cache


def save_encodings(data):
    with open(ENCODINGS_PATH, "wb") as f:
        pickle.dump(data, f)
    # Update cache
    global face_encodings_cache
    face_encodings_cache = {
        "encodings": data["encodings"],
        "names": data["names"],
        "last_updated": time.time(),
    }


def resize_frame(frame, scale=FRAME_SCALE):
    """Resize frame for faster processing"""
    width = int(frame.shape[1] * scale)
    height = int(frame.shape[0] * scale)
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)


def recognize_faces_in_frame(rgb_frame, known_encodings, known_names, scale=1.0):
    """Optimized face recognition in a frame"""
    # Detect faces using HOG (faster than CNN)
    face_locations = face_recognition.face_locations(
        rgb_frame, model=FACE_DETECTION_MODEL
    )

    if not face_locations:
        return []

    # Get face encodings
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    results = []
    for face_encoding, (top, right, bottom, left) in zip(
        face_encodings, face_locations
    ):
        name = "Unknown"
        confidence = 0.0

        if len(known_encodings) > 0:
            # Compare with known faces
            face_distances = face_recognition.face_distance(
                known_encodings, face_encoding
            )
            best_match_idx = np.argmin(face_distances)

            if face_distances[best_match_idx] < RECOGNITION_TOLERANCE:
                name = known_names[best_match_idx]
                confidence = 1 - face_distances[best_match_idx]

        # Scale location back to original size
        results.append(
            {
                "name": name,
                "confidence": float(confidence),
                "location": {
                    "top": int(top / scale),
                    "right": int(right / scale),
                    "bottom": int(bottom / scale),
                    "left": int(left / scale),
                },
            }
        )

    return results


# Active WebSocket connections
active_connections: List[WebSocket] = []


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main dashboard"""
    html_path = Path("index.html")
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Face Recognition System</h1><p>index.html not found</p>")


@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "message": "Optimized Face Recognition API",
        "status": "active",
        "optimizations": [
            "Frame downscaling",
            "Adaptive frame rate",
            "HOG face detection",
            "Encoding caching",
            "Image upload support",
            "Blink detection anti-spoofing",
        ],
    }


@app.post("/register")
async def register_face(username: str = Form(...), image: UploadFile = File(...)):
    """Register a new face with username"""
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")

        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        face_encodings = face_recognition.face_encodings(rgb_img)

        if len(face_encodings) == 0:
            raise HTTPException(status_code=400, detail="No face detected")
        if len(face_encodings) > 1:
            raise HTTPException(
                status_code=400,
                detail="Multiple faces detected. Please use image with single face.",
            )

        # Save to local directory (backward compatibility)
        user_dir = os.path.join(FACES_DIR, username)
        Path(user_dir).mkdir(exist_ok=True)
        img_path = os.path.join(user_dir, f"{len(os.listdir(user_dir))}.jpg")
        cv2.imwrite(img_path, img)

        # Save to PocketBase
        try:
            pocketbase_db.save_face_image(
                username=username,
                image_bytes=contents,
                encoding=face_encodings[0],
                filename=f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            )
            print(f"✅ Saved to PocketBase: {username}")
        except Exception as pb_error:
            print(f"⚠️ PocketBase save failed: {pb_error}")
            # Continue with pickle backup

        # Save to pickle (backward compatibility)
        data = load_encodings()
        data["encodings"].append(face_encodings[0])
        data["names"].append(username)
        save_encodings(data)

        return {
            "success": True,
            "message": f"Face registered for user: {username}",
            "total_faces": len(data["names"]),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/recognize-image")
async def recognize_image(image: UploadFile = File(...)):
    """Upload an image and recognize all faces in it"""
    try:
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")

        # Save uploaded image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        img_filename = f"{timestamp}_{image.filename}"
        img_path = os.path.join(IMAGES_DIR, img_filename)
        cv2.imwrite(img_path, img)

        # Load known faces
        data = load_encodings()

        if len(data["encodings"]) == 0:
            return {
                "success": True,
                "message": "No registered faces in database",
                "faces": [],
                "total_faces_detected": 0,
            }

        # Process image
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Detect and recognize faces
        face_locations = face_recognition.face_locations(rgb_img, model="hog")
        face_encodings = face_recognition.face_encodings(rgb_img, face_locations)

        recognized_faces = []
        for face_encoding, (top, right, bottom, left) in zip(
            face_encodings, face_locations
        ):
            name = "Unknown"
            confidence = 0.0

            if len(data["encodings"]) > 0:
                face_distances = face_recognition.face_distance(
                    data["encodings"], face_encoding
                )
                best_match_idx = np.argmin(face_distances)

                if face_distances[best_match_idx] < RECOGNITION_TOLERANCE:
                    name = data["names"][best_match_idx]
                    confidence = 1 - face_distances[best_match_idx]

            recognized_faces.append(
                {
                    "name": name,
                    "confidence": round(float(confidence), 4),
                    "location": {
                        "top": top,
                        "right": right,
                        "bottom": bottom,
                        "left": left,
                    },
                }
            )

        return {
            "success": True,
            "message": "Image processed successfully",
            "filename": img_filename,
            "faces": recognized_faces,
            "total_faces_detected": len(recognized_faces),
            "known_faces": [f for f in recognized_faces if f["name"] != "Unknown"],
            "unknown_faces": [f for f in recognized_faces if f["name"] == "Unknown"],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/scan-video")
async def scan_video(video: UploadFile = File(...)):
    """Scan video file for faces and return results (optimized)"""
    try:
        # Save uploaded video
        video_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{video.filename}"
        video_path = os.path.join(VIDEOS_DIR, video_filename)

        with open(video_path, "wb") as f:
            shutil.copyfileobj(video.file, f)

        # Load encodings
        data = load_encodings()
        if len(data["encodings"]) == 0:
            return {"success": False, "message": "No registered faces"}

        # Process video
        cap = cv2.VideoCapture(video_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        results = {
            "video_info": {
                "filename": video.filename,
                "fps": fps,
                "total_frames": total_frames,
                "duration": total_frames / fps if fps > 0 else 0,
            },
            "detections": [],
            "summary": {},
        }

        frame_count = 0
        detection_count = {}

        # Process video with frame skipping
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Process every Nth frame
            if frame_count % VIDEO_FRAME_SKIP == 0:
                # Resize frame for faster processing
                small_frame = resize_frame(frame, scale=FRAME_SCALE)
                rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

                # Recognize faces
                faces = recognize_faces_in_frame(
                    rgb_frame, data["encodings"], data["names"], scale=FRAME_SCALE
                )

                timestamp = frame_count / fps if fps > 0 else 0

                for face in faces:
                    if face["name"] != "Unknown":
                        username = face["name"]
                        detection_count[username] = detection_count.get(username, 0) + 1

                        results["detections"].append(
                            {
                                "frame": frame_count,
                                "timestamp": round(timestamp, 2),
                                "username": username,
                                "confidence": round(face["confidence"], 2),
                                "location": face["location"],
                            }
                        )

            frame_count += 1

        cap.release()

        # Create summary
        results["summary"] = {
            "total_detections": len(results["detections"]),
            "unique_users": list(detection_count.keys()),
            "detection_counts": detection_count,
            "frames_processed": frame_count // VIDEO_FRAME_SKIP,
        }

        # Save results to file
        result_filename = f"result_{video_filename}.json"
        result_path = os.path.join(RESULTS_DIR, result_filename)
        with open(result_path, "w") as f:
            json.dump(results, f, indent=2)

        return {"success": True, "results": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/scan-video-annotated")
async def scan_video_annotated(video: UploadFile = File(...)):
    """Scan video and create annotated output video (optimized)"""
    try:
        # Save uploaded video
        video_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{video.filename}"
        video_path = os.path.join(VIDEOS_DIR, video_filename)

        with open(video_path, "wb") as f:
            shutil.copyfileobj(video.file, f)

        # Load encodings
        data = load_encodings()
        if len(data["encodings"]) == 0:
            return {"success": False, "message": "No registered faces"}

        # Setup video capture and writer
        cap = cv2.VideoCapture(video_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        output_filename = f"annotated_{video_filename}"
        output_path = os.path.join(RESULTS_DIR, output_filename)

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        frame_count = 0
        detection_summary = {}
        last_faces = []  # Cache for face locations

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Detect faces every N frames, reuse for intermediate frames
            if frame_count % 3 == 0:
                small_frame = resize_frame(frame, scale=FRAME_SCALE)
                rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

                last_faces = recognize_faces_in_frame(
                    rgb_frame, data["encodings"], data["names"], scale=FRAME_SCALE
                )

            # Draw annotations using cached face data
            for face in last_faces:
                name = face["name"]
                confidence = face["confidence"]
                loc = face["location"]

                top, right, bottom, left = (
                    loc["top"],
                    loc["right"],
                    loc["bottom"],
                    loc["left"],
                )

                if name != "Unknown":
                    detection_summary[name] = detection_summary.get(name, 0) + 1

                # Draw rectangle and label
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

                label = f"{name} ({confidence:.2f})" if name != "Unknown" else name

                # Draw label background
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.6, 1)
                cv2.rectangle(
                    frame,
                    (left, bottom - 35),
                    (left + label_size[0], bottom),
                    color,
                    cv2.FILLED,
                )
                cv2.putText(
                    frame,
                    label,
                    (left + 6, bottom - 10),
                    cv2.FONT_HERSHEY_DUPLEX,
                    0.6,
                    (255, 255, 255),
                    1,
                )

            out.write(frame)
            frame_count += 1

        cap.release()
        out.release()

        return {
            "success": True,
            "message": "Video processed successfully",
            "output_file": output_filename,
            "summary": detection_summary,
            "total_frames": frame_count,
            "download_url": f"/download-result/{output_filename}",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download-result/{filename}")
async def download_result(filename: str):
    """Download processed video result"""
    file_path = os.path.join(RESULTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    def iterfile():
        with open(file_path, mode="rb") as f:
            yield from f

    return StreamingResponse(iterfile(), media_type="video/mp4")


@app.websocket("/ws/realtime-scan")
async def websocket_realtime_scan(websocket: WebSocket):
    """Optimized WebSocket for real-time video frame scanning with blink detection"""
    await websocket.accept()
    active_connections.append(websocket)

    try:
        data = load_encodings()
        frame_buffer = deque(maxlen=1)  # Only keep latest frame
        processing = False
        
        # Blink tracking per session
        session_blink_data = {}  # {face_id: {"blinks": [(timestamp, ear)], "first_seen": time}}

        async def process_frames():
            nonlocal processing
            while True:
                if len(frame_buffer) > 0 and not processing:
                    processing = True
                    frame_data = frame_buffer.popleft()

                    try:
                        # Decode base64 image
                        img_data = base64.b64decode(frame_data.split(",")[1])
                        nparr = np.frombuffer(img_data, np.uint8)
                        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                        # Downscale for faster processing
                        small_frame = resize_frame(frame, scale=FRAME_SCALE)
                        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

                        # Recognize faces
                        faces = recognize_faces_in_frame(
                            rgb_frame,
                            data["encodings"],
                            data["names"],
                            scale=FRAME_SCALE,
                        )
                        
                        # Get facial landmarks for blink detection
                        face_landmarks_list = face_recognition.face_landmarks(rgb_frame)
                        
                        current_time = time.time()
                        
                        # Add liveness detection to each face
                        for i, face in enumerate(faces):
                            # Create face identifier based on position (rounded for stability)
                            loc = face["location"]
                            # Round to nearest 10 pixels to handle small movements
                            face_id = f"{loc['top']//10}_{loc['left']//10}"
                            
                            # Initialize tracking for new faces
                            if face_id not in session_blink_data:
                                session_blink_data[face_id] = {
                                    "blinks": [],
                                    "first_seen": current_time,
                                    "last_ear": 0.0,
                                    "was_blinking": False,
                                    "closed_frames": 0  # Track consecutive closed frames
                                }
                            
                            # Get landmarks for this face if available
                            is_blinking = False
                            avg_ear = 0.0
                            
                            if i < len(face_landmarks_list):
                                is_blinking, avg_ear = detect_blink_from_landmarks(face_landmarks_list[i])
                                session_blink_data[face_id]["last_ear"] = avg_ear
                                
                                # Track consecutive closed frames for noise reduction
                                if is_blinking:
                                    session_blink_data[face_id]["closed_frames"] += 1
                                else:
                                    # Detect blink transition (closed -> open)
                                    # Only count if eyes were closed for minimum frames
                                    if session_blink_data[face_id]["closed_frames"] >= BLINK_CONSECUTIVE_FRAMES:
                                        # Valid blink completed
                                        session_blink_data[face_id]["blinks"].append((current_time, avg_ear))
                                    
                                    # Reset counter
                                    session_blink_data[face_id]["closed_frames"] = 0
                                
                                session_blink_data[face_id]["was_blinking"] = is_blinking
                            
                            # Clean old blink data (keep only within time window)
                            session_blink_data[face_id]["blinks"] = [
                                (t, ear) for t, ear in session_blink_data[face_id]["blinks"]
                                if current_time - t <= LIVENESS_TIME_WINDOW
                            ]
                            
                            # Calculate liveness status
                            time_since_first_seen = current_time - session_blink_data[face_id]["first_seen"]
                            blink_count = len(session_blink_data[face_id]["blinks"])
                            
                            # Determine liveness status with optimized logic
                            if time_since_first_seen < LIVENESS_TIME_WINDOW:
                                # Still in checking period
                                liveness_status = "checking"
                                progress_pct = int((time_since_first_seen / LIVENESS_TIME_WINDOW) * 100)
                                liveness_message = f"Checking... {progress_pct}% ({blink_count} blinks)"
                            elif blink_count >= MIN_BLINKS_FOR_LIVENESS:
                                # Sufficient blinks detected - confirmed live
                                liveness_status = "live"
                                blink_rate = blink_count / (time_since_first_seen / 60)  # blinks per minute
                                liveness_message = f"✓ Live ({blink_count} blinks, {blink_rate:.1f}/min)"
                            else:
                                # No sufficient blinks after window - suspected spoofing
                                liveness_status = "spoofing"
                                liveness_message = "⚠ Spoofing suspected (no blinks)"
                            
                            # Add liveness data to face result
                            face["liveness"] = {
                                "status": liveness_status,
                                "message": liveness_message,
                                "blink_count": blink_count,
                                "ear": round(avg_ear, 3),
                                "time_tracked": round(time_since_first_seen, 1)
                            }

                        # Send results back
                        await websocket.send_json({"success": True, "faces": faces})

                    except Exception as e:
                        await websocket.send_json({"success": False, "error": str(e)})

                    processing = False

                await asyncio.sleep(0.01)  # Small delay to prevent CPU overload

        # Start frame processor
        processor_task = asyncio.create_task(process_frames())

        while True:
            # Receive frame data
            frame_data = await websocket.receive_text()

            # Add to buffer (will drop old frames if processing is slow)
            frame_buffer.append(frame_data)

    except WebSocketDisconnect:
        active_connections.remove(websocket)
        if "processor_task" in locals():
            processor_task.cancel()
    except Exception as e:
        await websocket.send_json({"success": False, "error": str(e)})
        active_connections.remove(websocket)


@app.get("/users")
async def get_users():
    """Get all registered users with images from PocketBase"""
    try:
        # Try to get users from PocketBase first
        pb_users = pocketbase_db.get_all_users()
        
        if pb_users:
            # Return PocketBase data with image URLs
            return {
                "success": True,
                "users": [u["username"]for u in pb_users],
                "total": len(pb_users),
                "user_face_counts": {u["username"]: u["image_count"] for u in pb_users},
                "user_images": {u["username"]: u["image_url"] for u in pb_users}
            }
    except Exception as e:
        print(f"⚠️ PocketBase error: {e}, falling back to pickle")
    
    # Fallback to pickle data
    data = load_encodings()
    unique_users = list(set(data["names"]))
    user_counts = {user: data["names"].count(user) for user in unique_users}
    return {
        "success": True,
        "users": unique_users,
        "total": len(unique_users),
        "user_face_counts": user_counts,
    }


@app.delete("/delete-user/{username}")
async def delete_user(username: str):
    """Delete a registered user from PocketBase and local storage"""
    try:
        # Delete from PocketBase
        try:
            pb_success = pocketbase_db.delete_user(username)
            if pb_success:
                print(f"✅ Deleted from PocketBase: {username}")
        except Exception as pb_error:
            print(f"⚠️ PocketBase delete failed: {pb_error}")
        
        # Delete from pickle (backward compatibility)
        data = load_encodings()
        indices_to_remove = [
            i for i, name in enumerate(data["names"]) if name == username
        ]

        if not indices_to_remove:
            raise HTTPException(status_code=404, detail="User not found")

        data["encodings"] = [
            enc for i, enc in enumerate(data["encodings"]) if i not in indices_to_remove
        ]
        data["names"] = [
            name for i, name in enumerate(data["names"]) if i not in indices_to_remove
        ]
        save_encodings(data)

        user_dir = os.path.join(FACES_DIR, username)
        if os.path.exists(user_dir):
            shutil.rmtree(user_dir)

        return {"success": True, "message": f"User {username} deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/retrain")
async def retrain_model():
    """Retrain model with all registered faces"""
    try:
        data = {"encodings": [], "names": []}

        for username in os.listdir(FACES_DIR):
            user_dir = os.path.join(FACES_DIR, username)
            if os.path.isdir(user_dir):
                for img_file in os.listdir(user_dir):
                    if img_file.lower().endswith((".jpg", ".jpeg", ".png")):
                        img_path = os.path.join(user_dir, img_file)
                        img = cv2.imread(img_path)
                        if img is not None:
                            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                            encodings = face_recognition.face_encodings(rgb_img)
                            if encodings:
                                data["encodings"].append(encodings[0])
                                data["names"].append(username)

        save_encodings(data)
        return {
            "success": True,
            "message": "Model retrained successfully",
            "total_faces": len(data["names"]),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    data = load_encodings()
    unique_users = list(set(data["names"]))

    video_count = len(
        [f for f in os.listdir(VIDEOS_DIR) if f.endswith((".mp4", ".avi", ".mov"))]
    )
    result_count = len(
        [f for f in os.listdir(RESULTS_DIR) if f.endswith((".mp4", ".json"))]
    )
    image_count = len(
        [f for f in os.listdir(IMAGES_DIR) if f.endswith((".jpg", ".jpeg", ".png"))]
    )

    return {
        "success": True,
        "registered_users": len(unique_users),
        "total_face_encodings": len(data["names"]),
        "uploaded_videos": video_count,
        "processed_results": result_count,
        "uploaded_images": image_count,
        "optimizations": {
            "frame_scale": FRAME_SCALE,
            "realtime_frame_skip": REALTIME_FRAME_SKIP,
            "video_frame_skip": VIDEO_FRAME_SKIP,
            "detection_model": FACE_DETECTION_MODEL,
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

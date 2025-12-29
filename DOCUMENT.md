# YOLOv8 Face Detection Model Download Guide

## 🎯 Option 1: Automatic Download (Recommended)

The easiest way is to use a pre-trained YOLOv8 model that will auto-download:

### Update your `main.py`:
```python
# Replace the MODEL_PATH line with:
MODEL_PATH = "yolov8n.pt"  # Will auto-download from Ultralytics

# Or use medium model for better accuracy:
MODEL_PATH = "yolov8m.pt"
```

The Ultralytics library will automatically download the model on first run.

---

## 🎯 Option 2: Download YOLOv8-Face (Best for Faces)

YOLOv8-Face is specifically trained for face detection and gives better results:

### Method A: Direct Download
```bash
# Download from GitHub
wget https://github.com/akanametov/yolov8-face/releases/download/v0.0.0/yolov8n-face.pt

# Or using curl
curl -L -o yolov8n-face.pt https://github.com/akanametov/yolov8-face/releases/download/v0.0.0/yolov8n-face.pt
```

### Method B: Using Python Script
Create a file `download_model.py`:

```python
import gdown
import os

# Google Drive link for YOLOv8-Face
# Alternative sources:
urls = {
    'yolov8n-face': 'https://github.com/derronqi/yolov8-face/releases/download/v0.0.0/yolov8n-face.pt',
    'yolov8s-face': 'https://github.com/derronqi/yolov8-face/releases/download/v0.0.0/yolov8s-face.pt',
    'yolov8m-face': 'https://github.com/derronqi/yolov8-face/releases/download/v0.0.0/yolov8m-face.pt',
}

def download_model(model_name='yolov8n-face'):
    import urllib.request
    
    url = urls.get(model_name)
    if not url:
        print(f"Model {model_name} not found!")
        return
    
    filename = f"{model_name}.pt"
    
    if os.path.exists(filename):
        print(f"{filename} already exists!")
        return
    
    print(f"Downloading {model_name}...")
    urllib.request.urlretrieve(url, filename)
    print(f"Downloaded {filename} successfully!")

if __name__ == "__main__":
    download_model('yolov8n-face')  # Change to 's' or 'm' for larger models
```

Run it:
```bash
python download_model.py
```

---

## 🎯 Option 3: Clone the YOLOv8-Face Repository

```bash
# Clone the repository
git clone https://github.com/derronqi/yolov8-face.git
cd yolov8-face

# Download the pre-trained weights
# Links are in the repository README
```

---

## 🎯 Option 4: Use Standard YOLOv8 with Custom Training

If you want to train your own face detection model:

```bash
# Install ultralytics
pip install ultralytics

# Download base model
from ultralytics import YOLO

# This will auto-download
model = YOLO('yolov8n.pt')

# Train on face dataset (you need a face detection dataset)
# model.train(data='face_dataset.yaml', epochs=100)
```

---

## 🔄 Alternative: Update Backend to Not Require Specific Model

Update your `main.py` to be more flexible:

```python
# At the top of main.py, replace the model loading section:

import os
from pathlib import Path

# Try to load face-specific model, fall back to general model
MODEL_PATHS = [
    "yolov8n-face.pt",
    "yolov8n.pt",
    "yolov8s.pt",
]

yolo_model = None
for model_path in MODEL_PATHS:
    try:
        if os.path.exists(model_path):
            yolo_model = YOLO(model_path)
            print(f"✅ Loaded model: {model_path}")
            break
        else:
            # Try to download standard YOLO model
            if model_path == "yolov8n.pt":
                print(f"📥 Downloading {model_path}...")
                yolo_model = YOLO(model_path)  # Auto-downloads
                print(f"✅ Downloaded and loaded: {model_path}")
                break
    except Exception as e:
        print(f"⚠️ Could not load {model_path}: {e}")
        continue

if yolo_model is None:
    print("⚠️ Warning: No YOLO model loaded. Face detection will be skipped.")
    print("💡 To improve accuracy, download yolov8n-face.pt")
```

---

## 📦 Available Model Sizes

| Model | Size | Speed | Accuracy |
|-------|------|-------|----------|
| yolov8n-face.pt | 6MB | Fastest | Good |
| yolov8s-face.pt | 22MB | Fast | Better |
| yolov8m-face.pt | 52MB | Medium | Best |

---

## ✅ Verify Model Download

After downloading, verify it works:

```python
from ultralytics import YOLO

# Test loading the model
model = YOLO('yolov8n-face.pt')
print("✅ Model loaded successfully!")

# Test inference on a sample image
import cv2
img = cv2.imread('test_image.jpg')
results = model(img)
print(f"✅ Detected {len(results[0].boxes)} faces")
```

---

## 🐛 Troubleshooting

### Error: "Model file not found"
- Ensure the .pt file is in the same directory as main.py
- Check the MODEL_PATH variable matches the filename exactly

### Error: "Could not load model"
- Try using the standard yolov8n.pt first
- Check if PyTorch is installed: `pip install torch torchvision`

### Slow downloads
- Use a download manager
- Try different mirror links
- Use the auto-download option (yolov8n.pt)

---

## 🚀 Quick Start (No Manual Download)

The simplest approach - just use the auto-download:

1. Update `main.py`:
```python
MODEL_PATH = "yolov8n.pt"  # Will auto-download
```

2. Run the server:
```bash
python main.py
```

3. The model will download automatically on first run!

---

## 📚 Additional Resources

- **Ultralytics Docs**: https://docs.ultralytics.com/
- **YOLOv8-Face GitHub**: https://github.com/derronqi/yolov8-face
- **Model Hub**: https://github.com/ultralytics/ultralytics

---

## 💡 Recommendation

**For best results**: Use the auto-download method with `yolov8n.pt` first to test your system, then upgrade to `yolov8n-face.pt` for better face detection accuracy when you're ready.
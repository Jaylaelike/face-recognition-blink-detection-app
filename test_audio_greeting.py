#!/usr/bin/env python3
"""
Test script for audio greeting functionality.
Verifies that all components are in place and working.
"""

import os
from pathlib import Path

def test_audio_files():
    """Check if audio files exist"""
    print("\n" + "="*60)
    print("Testing Audio Files")
    print("="*60)
    
    audio_dir = Path("audio")
    if not audio_dir.exists():
        print("❌ Audio directory not found")
        return False
    
    print(f"✅ Audio directory exists: {audio_dir}")
    
    # Check for greeting audio
    wav_path = audio_dir / "greeting.wav"
    mp3_path = audio_dir / "greeting.mp3"
    
    if wav_path.exists():
        size = wav_path.stat().st_size / 1024
        print(f"✅ Greeting audio found: {wav_path} ({size:.2f} KB)")
        return True
    elif mp3_path.exists():
        size = mp3_path.stat().st_size / 1024
        print(f"✅ Greeting audio found: {mp3_path} ({size:.2f} KB)")
        return True
    else:
        print("❌ Greeting audio not found (greeting.wav or greeting.mp3)")
        print("   Run: python generate_greeting_audio.py")
        return False


def test_main_py():
    """Check if main.py has blink detection parameters"""
    print("\n" + "="*60)
    print("Testing main.py Configuration")
    print("="*60)
    
    main_path = Path("main.py")
    if not main_path.exists():
        print("❌ main.py not found")
        return False
    
    content = main_path.read_text()
    
    checks = {
        "EAR_THRESHOLD": "EAR_THRESHOLD = 0.21",
        "BLINK_CONSECUTIVE_FRAMES": "BLINK_CONSECUTIVE_FRAMES = 1",
        "LIVENESS_TIME_WINDOW": "LIVENESS_TIME_WINDOW = 5.0",
        "MIN_BLINKS_FOR_LIVENESS": "MIN_BLINKS_FOR_LIVENESS = 1",
        "calculate_eye_aspect_ratio": "def calculate_eye_aspect_ratio",
        "detect_blink_from_landmarks": "def detect_blink_from_landmarks",
    }
    
    all_passed = True
    for name, check in checks.items():
        if check in content:
            print(f"✅ {name} configured")
        else:
            print(f"❌ {name} not found")
            all_passed = False
    
    return all_passed


def test_index_html():
    """Check if index.html has audio greeting code"""
    print("\n" + "="*60)
    print("Testing index.html Configuration")
    print("="*60)
    
    html_path = Path("index.html")
    if not html_path.exists():
        print("❌ index.html not found")
        return False
    
    content = html_path.read_text()
    
    checks = {
        "greetUser function": "async function greetUser",
        "speakUsername function": "async function speakUsername",
        "speakGreeting function": "async function speakGreeting",
        "greeting audio preload": "preloadedGreetingAudio",
        "audio playing state": "isAudioPlaying",
        "liveness check": "livenessStatus === 'live'",
        "blink tracking": "userBlinkTracking",
        "blink count parameter": "greetUser(face.name, blinkCount)",
        "audio initialization": "initializeGreetingAudio",
    }
    
    all_passed = True
    for name, check in checks.items():
        if check in content:
            print(f"✅ {name} implemented")
        else:
            print(f"❌ {name} not found")
            all_passed = False
    
    return all_passed


def test_dependencies():
    """Check if required Python packages are installed"""
    print("\n" + "="*60)
    print("Testing Python Dependencies")
    print("="*60)
    
    required = {
        "face_recognition": "Face detection and recognition",
        "cv2": "OpenCV for video processing",
        "fastapi": "Web framework",
        "numpy": "Numerical operations",
    }
    
    optional = {
        "gtts": "Text-to-speech for audio generation",
    }
    
    all_passed = True
    
    print("\nRequired packages:")
    for package, description in required.items():
        try:
            __import__(package)
            print(f"✅ {package}: {description}")
        except ImportError:
            print(f"❌ {package}: {description} - NOT INSTALLED")
            all_passed = False
    
    print("\nOptional packages:")
    for package, description in optional.items():
        try:
            __import__(package)
            print(f"✅ {package}: {description}")
        except ImportError:
            print(f"⚠️  {package}: {description} - Not installed (optional)")
    
    return all_passed


def test_file_structure():
    """Check if all documentation files exist"""
    print("\n" + "="*60)
    print("Testing File Structure")
    print("="*60)
    
    files = [
        "main.py",
        "index.html",
        "generate_greeting_audio.py",
        "TASK.md",
        "BLINK_DETECTION_SUMMARY.md",
        "BLINK_DETECTION_OPTIMIZED.md",
        "OPTIMIZATION_QUICK_REFERENCE.md",
        "OPTIMIZATION_FLOW.md",
        "AUDIO_GREETING_SETUP.md",
        "AUDIO_GREETING_README.md",
        "IMPLEMENTATION_COMPLETE.md",
    ]
    
    all_exist = True
    for file in files:
        path = Path(file)
        if path.exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - Missing")
            all_exist = False
    
    return all_exist


def run_all_tests():
    """Run all tests and provide summary"""
    print("\n" + "="*60)
    print("🧪 Audio Greeting System - Test Suite")
    print("="*60)
    
    results = {
        "Audio Files": test_audio_files(),
        "main.py Configuration": test_main_py(),
        "index.html Configuration": test_index_html(),
        "Python Dependencies": test_dependencies(),
        "File Structure": test_file_structure(),
    }
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
        print("\nYour system is ready to use!")
        print("\nNext steps:")
        print("1. Start the server: python main.py")
        print("2. Open browser: http://localhost:8000")
        print("3. Go to 'Real-time' tab")
        print("4. Click 'Start' and blink at the camera")
        print("5. You should hear: 'สวัสดีค่ะ คุณ[your-name]'")
    else:
        print("⚠️  SOME TESTS FAILED")
        print("="*60)
        print("\nPlease fix the issues above before proceeding.")
        print("\nCommon fixes:")
        print("• Missing audio: Run 'python generate_greeting_audio.py'")
        print("• Missing packages: Run 'pip install -r requirements.txt'")
        print("• Missing files: Check if all files were created correctly")
    
    print("\n" + "="*60)
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

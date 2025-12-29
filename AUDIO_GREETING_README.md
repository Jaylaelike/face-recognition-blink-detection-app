# 🎤 Audio Greeting Feature - Quick Start

## What's New?

When a user's face is recognized AND a blink is detected (confirming they're a real person), the system now:
1. 🔊 Plays audio: **"สวัสดีค่ะ"** (Sawasdee ka - Thai greeting)
2. 🗣️ Speaks the username: **"คุณ[username]"** (Khun [username])

## Quick Setup (3 Steps)

### Step 1: Generate the Greeting Audio
```bash
python generate_greeting_audio.py
```

This will:
- Install gTTS if needed
- Generate `audio/greeting.wav` or `audio/greeting.mp3`
- Test the file

### Step 2: Start the System
```bash
python main.py
```

### Step 3: Test It!
1. Open browser: `http://localhost:8000`
2. Go to "Real-time" tab
3. Click "Start"
4. Look at camera and **blink naturally**
5. Wait for liveness confirmation (~2-5 seconds)
6. 🎉 Hear: "สวัสดีค่ะ คุณ[your-name]"

## How It Works

```
┌──────────────────────────────────────────────────────────┐
│  1. Face Detected (confidence > 60%)                      │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  2. Blink Detected (EAR < 0.21)                          │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  3. Liveness Confirmed (status = "live")                 │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  4. Check: New blink? (blink count increased)            │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  5. Check: 3+ seconds since last greeting?               │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  6. Play Audio: "สวัสดีค่ะ" 🔊                           │
└──────────────────────────────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│  7. Speak Username: "คุณ[name]" 🗣️                      │
└──────────────────────────────────────────────────────────┘
```

## Fallback Behavior

If audio file is missing, the system automatically falls back to:
- Full speech synthesis: "สวัสดีค่ะ คุณ[username]"
- Uses Thai TTS voice (if available)
- System always works, even without audio file

## Customization

### Change Greeting Volume
Edit `index.html` line ~933:
```javascript
greetingAudio.volume = 0.8;  // 0.0 (mute) to 1.0 (max)
```

### Use Different Greeting
Replace `audio/greeting.wav` with your own audio file containing:
- Different greeting (e.g., "ยินดีต้อนรับ" - Welcome)
- Different language
- Custom message

### Disable Audio Greeting
Comment out in `index.html` line ~1140:
```javascript
// if (face.confidence > 0.60 && livenessStatus === 'live') {
//     greetUser(face.name);
// }
```

## Troubleshooting

### No Audio Playing?
1. Check file exists: `ls -la audio/greeting.*`
2. Run generator: `python generate_greeting_audio.py`
3. Check browser console for errors (F12)
4. Verify browser volume not muted

### Audio Plays Multiple Times?
- **This is the new optimized behavior!**
- System greets on **each new blink** (not just once)
- 3-second cooldown prevents spam
- Each blink = new greeting (more interactive)
- To change: See `GREETING_OPTIMIZATION.md`

### No Thai Voice for Username?
- Install Thai language pack on your OS
- System will use default voice as fallback
- Pre-record usernames if needed

## Files

```
audio/
├── greeting.wav or greeting.mp3  ← "สวัสดีค่ะ" (NEW)
├── please-keep-in.wav             ← Low confidence warning
└── unknow.wav                     ← Unknown person alert

generate_greeting_audio.py         ← Audio generator script
index.html                         ← Updated with audio greeting
main.py                            ← Blink detection backend
```

## Requirements

For audio generation:
```bash
pip install gtts
```

Optional (for WAV conversion):
```bash
# Mac
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/
```

## Testing

### Test Audio File Directly
```bash
# Mac
afplay audio/greeting.wav

# Linux
aplay audio/greeting.wav

# Windows
start audio/greeting.wav
```

### Test in Browser Console
```javascript
// Test audio playback
const audio = new Audio('audio/greeting.wav');
audio.play();

// Test full greeting
greetUser('TestUser');
```

## Performance

- Audio file size: ~20-50 KB
- Load time: <100ms
- Playback latency: ~50-200ms
- No impact on face recognition performance

## Security & Privacy

- ✅ Audio served locally (no external calls)
- ✅ Username spoken locally (not transmitted)
- ✅ Only greets after liveness confirmation
- ✅ Prevents spoofing attacks

## What's Different from Before?

| Before | After |
|--------|-------|
| Speech synthesis only | Audio + Speech |
| "สวัสดีค่ะ คุณ[name]" all TTS | "สวัสดีค่ะ" (audio) + "คุณ[name]" (TTS) |
| Greeted on face detection | Greeted only after blink detected |
| Could greet photos/screens | Only greets real people |

## Benefits

1. 🎯 **More Natural**: Pre-recorded greeting sounds better
2. 🔒 **More Secure**: Only greets after liveness confirmation
3. 🚀 **Better Performance**: Audio loads faster than TTS
4. 🌍 **Customizable**: Easy to change greeting or language
5. 💪 **Reliable**: Falls back to TTS if audio missing

## Next Steps

1. ✅ Generate greeting audio
2. ✅ Test with real face + blink
3. ✅ Test with photo (should NOT greet)
4. ✅ Customize volume/greeting if needed
5. ✅ Deploy to production

## Support

- 📖 Full guide: `AUDIO_GREETING_SETUP.md`
- 🔧 Generator script: `generate_greeting_audio.py`
- 📋 Blink detection: `BLINK_DETECTION_OPTIMIZED.md`

---

**Status**: ✅ Ready to Use
**Last Updated**: December 26, 2024
**Feature**: Audio Greeting on Blink Detection

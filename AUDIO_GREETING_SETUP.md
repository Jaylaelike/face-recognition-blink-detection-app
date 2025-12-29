# Audio Greeting Setup Guide

## Overview

The system now plays an audio greeting "สวัสดีค่ะ" (Sawasdee ka) when a blink is detected and the user is confirmed as live, followed by speaking the username.

## How It Works

```
Blink Detected → Liveness Confirmed → Play Audio "สวัสดีค่ะ" → Speak Username
```

### Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  Face Detected + Blink Detected + Liveness = "live"         │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Check if user already greeted (prevent spam)                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Play audio/greeting.wav ("สวัสดีค่ะ")                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Speak username using Thai TTS ("คุณ[username]")            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Mark user as greeted (won't greet again until reset)        │
└─────────────────────────────────────────────────────────────┘
```

## Required Audio File

### File Location
```
audio/greeting.wav
```

### File Specifications
- **Format**: WAV (recommended) or MP3
- **Content**: Thai greeting "สวัสดีค่ะ" (Sawasdee ka)
- **Duration**: 1-2 seconds
- **Sample Rate**: 44.1 kHz or 48 kHz
- **Bit Depth**: 16-bit
- **Channels**: Mono or Stereo
- **Volume**: Normalized to -3dB to -6dB

## Creating the Audio File

### Option 1: Record Your Own Voice
```bash
# Using ffmpeg to record
ffmpeg -f avfoundation -i ":0" -t 2 audio/greeting.wav

# Or use any audio recording software:
# - Audacity (Free)
# - GarageBand (Mac)
# - Voice Recorder (Windows)
```

### Option 2: Use Text-to-Speech
```python
# Using gTTS (Google Text-to-Speech)
from gtts import gTTS

text = "สวัสดีค่ะ"
tts = gTTS(text=text, lang='th', slow=False)
tts.save('audio/greeting.wav')
```

### Option 3: Use Online TTS Services
1. Go to: https://ttsmp3.com/text-to-speech/Thai/
2. Enter: "สวัสดีค่ะ"
3. Select Thai voice (female recommended)
4. Download as WAV
5. Save to `audio/greeting.wav`

### Option 4: Use Professional Voice
- Hire a Thai voice actor on Fiverr or similar platforms
- Request: "Please record 'สวัสดีค่ะ' in a friendly, professional tone"
- Provide specifications above

## Testing the Audio

### Test in Browser Console
```javascript
// Test audio playback
const audio = new Audio('audio/greeting.wav');
audio.play();

// Test full greeting flow
greetUser('TestUser');
```

### Test with Real System
1. Start the server: `python main.py`
2. Open browser: `http://localhost:8000`
3. Go to "Real-time" tab
4. Click "Start"
5. Look at camera and blink
6. Should hear: "สวัสดีค่ะ" + your username

## Fallback Behavior

If `audio/greeting.wav` is not found, the system will:
1. Log a warning in console
2. Fall back to speech synthesis for full greeting
3. Speak "สวัสดีค่ะ คุณ[username]" using Thai TTS

This ensures the system always works, even without the audio file.

## Code Implementation

### Main Greeting Function
```javascript
async function greetUser(username) {
    // Skip if already greeted
    if (greetedUsers.has(username)) return;
    
    // Play "สวัสดีค่ะ" audio
    const greetingAudio = new Audio('audio/greeting.wav');
    greetingAudio.volume = 0.8;
    
    // On audio end, speak username
    greetingAudio.onended = async () => {
        await speakUsername(username);
    };
    
    // On error, use full speech synthesis
    greetingAudio.onerror = async () => {
        await speakGreeting(username);
    };
    
    await greetingAudio.play();
    greetedUsers.add(username);
}
```

### Trigger Condition
```javascript
// Only greet when:
// 1. Face is known (confidence > 60%)
// 2. Liveness is confirmed (status = "live")
// 3. User hasn't been greeted yet

if (face.confidence > 0.60 && livenessStatus === 'live') {
    greetUser(face.name);
}
```

## Customization

### Change Greeting Volume
```javascript
greetingAudio.volume = 0.8;  // 0.0 to 1.0
```

### Change Speech Rate
```javascript
utterance.rate = 0.9;  // 0.1 to 10 (1.0 is normal)
```

### Change Greeting Text
```javascript
// For different greeting
const greetingText = `ยินดีต้อนรับ คุณ${username}`;  // "Welcome, [username]"
```

### Add Multiple Greetings
```javascript
const greetings = [
    'audio/greeting1.wav',  // สวัสดีค่ะ
    'audio/greeting2.wav',  // ยินดีต้อนรับ
    'audio/greeting3.wav'   // สวัสดีตอนเช้า
];

// Random greeting
const randomGreeting = greetings[Math.floor(Math.random() * greetings.length)];
const greetingAudio = new Audio(randomGreeting);
```

### Time-based Greetings
```javascript
function getTimeBasedGreeting() {
    const hour = new Date().getHours();
    if (hour < 12) return 'audio/morning.wav';      // สวัสดีตอนเช้า
    if (hour < 18) return 'audio/afternoon.wav';    // สวัสดีตอนบ่าย
    return 'audio/evening.wav';                     // สวัสดีตอนเย็น
}
```

## Troubleshooting

### Audio Not Playing
1. **Check file exists**: `ls -la audio/greeting.wav`
2. **Check browser console** for errors
3. **Test audio file**: Open directly in browser
4. **Check volume**: System and browser volume not muted
5. **Check format**: Browser supports WAV/MP3

### Audio Plays Multiple Times
- System tracks greeted users in `greetedUsers` Set
- Reset when scanning stops
- Check console logs for duplicate calls

### Audio Cuts Off
- Increase audio file duration
- Add padding/silence at end
- Check `onended` event timing

### No Thai Voice for Username
- Install Thai language pack on OS
- Use online TTS service
- Pre-record common usernames

## File Structure

```
project/
├── audio/
│   ├── greeting.wav          ← "สวัสดีค่ะ" (NEW)
│   ├── please-keep-in.wav    ← Low confidence warning
│   └── unknow.wav            ← Unknown person alert
├── index.html                ← Updated with audio greeting
└── main.py                   ← Blink detection backend
```

## Performance Considerations

- Audio file size: Keep under 100KB for fast loading
- Preload audio: Consider preloading on page load
- Cache audio: Browser will cache after first play
- Latency: ~50-200ms from blink detection to audio start

## Security & Privacy

- Audio files are served from local server
- No external API calls for greeting
- Username spoken locally (not sent anywhere)
- User consent: Consider adding audio permission prompt

## Future Enhancements

- [ ] Multiple language support
- [ ] Personalized greetings per user
- [ ] Time-based greetings (morning/afternoon/evening)
- [ ] Emotion-based greetings (smile detection)
- [ ] Background music during greeting
- [ ] Voice customization options

## Quick Setup Script

```bash
#!/bin/bash
# setup_greeting.sh

# Create audio directory if not exists
mkdir -p audio

# Download sample greeting (if available)
# curl -o audio/greeting.wav https://your-server.com/greeting.wav

# Or generate using gTTS
python3 << EOF
from gtts import gTTS
tts = gTTS(text="สวัสดีค่ะ", lang='th', slow=False)
tts.save('audio/greeting.wav')
print("✅ Greeting audio created!")
EOF

# Test the file
echo "Testing audio file..."
afplay audio/greeting.wav  # Mac
# or
# aplay audio/greeting.wav  # Linux
# or
# start audio/greeting.wav  # Windows

echo "✅ Setup complete!"
```

## Summary

The system now provides a more natural greeting experience:
1. ✅ Plays audio "สวัสดีค่ะ" when blink detected
2. ✅ Speaks username using Thai TTS
3. ✅ Falls back to full speech synthesis if audio missing
4. ✅ Prevents greeting spam with tracking
5. ✅ Only greets when liveness confirmed

This creates a welcoming, secure, and professional user experience!

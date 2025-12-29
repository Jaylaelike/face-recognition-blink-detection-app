# Greeting Optimization - Blink-Based Triggering

## Overview

The greeting system has been optimized to play audio **each time a new blink is detected**, not just once per session. This creates a more responsive and natural interaction.

## Previous Behavior ❌

```
User appears → Blink detected → Greeted → Added to "greeted users" set
                                              ↓
                                    Never greeted again until scanning stops
```

**Problem**: User could blink multiple times but only get greeted once per session.

## New Behavior ✅

```
User appears → Blink 1 detected → Greeted (blink count: 1)
                                        ↓
               Blink 2 detected → Greeted again (blink count: 2)
                                        ↓
               Blink 3 detected → Greeted again (blink count: 3)
                                        ↓
               And so on...
```

**Benefit**: Each new blink triggers a greeting, creating more interactive experience.

## How It Works

### 1. Blink Count Tracking
```javascript
let userBlinkTracking = new Map();
// Structure: { 
//   username: { 
//     lastBlinkCount: 0,    // Last blink count when greeted
//     lastGreetTime: 0      // Timestamp of last greeting
//   } 
// }
```

### 2. Greeting Logic
```javascript
async function greetUser(username, blinkCount) {
    const tracking = userBlinkTracking.get(username);
    
    // Only greet if:
    // 1. Blink count has increased (new blink)
    if (blinkCount <= tracking.lastBlinkCount) {
        return; // No new blink, skip
    }
    
    // 2. At least 3 seconds since last greeting (prevent spam)
    if (now - tracking.lastGreetTime < 3000) {
        return; // Too soon, skip
    }
    
    // Play greeting audio + speak username
    // ...
    
    // Update tracking
    tracking.lastBlinkCount = blinkCount;
    tracking.lastGreetTime = now;
}
```

### 3. Trigger Condition
```javascript
// Called every frame when face is detected
if (face.confidence > 0.60 && livenessStatus === 'live') {
    const blinkCount = liveness.blink_count || 0;
    greetUser(face.name, blinkCount);
}
```

## Example Scenario

### Timeline
```
0s:  User appears, face detected
     Status: "checking"
     Blink count: 0
     → No greeting (not live yet)

2s:  First blink detected
     Status: "live"
     Blink count: 1
     → 🔊 "สวัสดีค่ะ คุณJohn" (GREETED)

4s:  Still live, no new blink
     Status: "live"
     Blink count: 1
     → No greeting (same blink count)

6s:  Second blink detected
     Status: "live"
     Blink count: 2
     → 🔊 "สวัสดีค่ะ คุณJohn" (GREETED AGAIN)

8s:  Third blink detected
     Status: "live"
     Blink count: 3
     → 🔊 "สวัสดีค่ะ คุณJohn" (GREETED AGAIN)
```

## Anti-Spam Protection

### 3-Second Cooldown
Even if blink count increases, greeting won't play if less than 3 seconds since last greeting.

```javascript
if (now - tracking.lastGreetTime < 3000) {
    console.log('⏭️ Skipping - Too soon');
    return;
}
```

**Example**:
```
0s:  Blink 1 → Greeted
1s:  Blink 2 → Skipped (only 1s since last greeting)
2s:  Blink 3 → Skipped (only 2s since last greeting)
4s:  Blink 4 → Greeted (4s since last greeting, OK!)
```

## Benefits

### 1. More Interactive
- User gets feedback for each blink
- Creates engaging experience
- Confirms system is actively monitoring

### 2. Natural Behavior
- Mimics human interaction (greeting on each acknowledgment)
- Blinks are natural user actions
- Not intrusive (3s cooldown prevents spam)

### 3. Better Testing
- Easy to test multiple greetings
- Verify audio works consistently
- Debug greeting logic

### 4. Flexible Control
- Can adjust cooldown period
- Can change blink count threshold
- Can disable per-blink greeting if needed

## Configuration

### Adjust Cooldown Period
```javascript
// In greetUser function (index.html)
if (now - tracking.lastGreetTime < 3000) {  // 3 seconds
    return;
}

// Change to 5 seconds:
if (now - tracking.lastGreetTime < 5000) {
    return;
}

// Change to 1 second (more frequent):
if (now - tracking.lastGreetTime < 1000) {
    return;
}
```

### Require Multiple Blinks Before Greeting
```javascript
// Only greet after 2+ blinks
if (blinkCount < 2) {
    return;
}
```

### Greet Only Once (Old Behavior)
```javascript
// Skip if already greeted at all
if (tracking.lastBlinkCount > 0) {
    return;
}
```

## Comparison

| Feature | Old Behavior | New Behavior |
|---------|-------------|--------------|
| Greeting Trigger | Once per session | Each new blink |
| Blink Tracking | No | Yes (per user) |
| Spam Protection | Session-based | Time-based (3s) |
| User Feedback | One-time | Continuous |
| Interactivity | Low | High |
| Testing | Requires restart | Easy repeated testing |

## Use Cases

### High Security Environment
```javascript
// Greet only on first blink
if (tracking.lastBlinkCount > 0) return;
```
- Minimal audio distraction
- One confirmation per person
- Professional setting

### Interactive Kiosk
```javascript
// Greet on every blink (current)
if (blinkCount <= tracking.lastBlinkCount) return;
if (now - tracking.lastGreetTime < 3000) return;
```
- Engaging user experience
- Confirms system responsiveness
- Retail/entertainment setting

### High Traffic Area
```javascript
// Longer cooldown to reduce noise
if (now - tracking.lastGreetTime < 10000) return;
```
- Reduces audio spam
- Still provides feedback
- Busy environments

## Debugging

### Console Logs
The system logs detailed information:

```javascript
// When greeting is triggered:
🎤 GREET USER FUNCTION CALLED (NEW BLINK DETECTED)
Username: John
Blink count: 2 (was: 1)

// When skipped (no new blink):
⏭️ Skipping - No new blink detected (current: 2 last: 2)

// When skipped (too soon):
⏭️ Skipping - Too soon since last greeting (1.5s ago)
```

### Testing Commands
```javascript
// In browser console:

// Check current tracking
console.log(userBlinkTracking);

// Clear tracking (force re-greeting)
userBlinkTracking.clear();

// Manually trigger greeting
greetUser('TestUser', 1);
```

## Performance Impact

- **Memory**: +~100 bytes per user (Map entry)
- **CPU**: Negligible (simple comparison)
- **Network**: None (local only)
- **Audio**: Same as before

## Edge Cases Handled

### 1. Rapid Blinking
```
User blinks 5 times in 2 seconds
→ Only first blink triggers greeting
→ Others skipped due to 3s cooldown
```

### 2. Long Absence
```
User blinks, leaves, returns, blinks again
→ Tracking persists until scanning stops
→ New blink triggers greeting
```

### 3. Multiple Users
```
User A blinks → Greeted
User B blinks → Greeted
User A blinks again → Greeted (independent tracking)
```

### 4. Scanning Restart
```
Stop scanning → userBlinkTracking.clear()
Start scanning → Fresh tracking for all users
```

## Future Enhancements

- [ ] Configurable cooldown per user
- [ ] Different greetings based on blink count
- [ ] Blink pattern recognition (e.g., double blink = special greeting)
- [ ] Greeting intensity based on blink frequency
- [ ] Time-of-day based cooldown adjustment

## Summary

The optimized greeting system:
- ✅ Greets on **each new blink** (not just once)
- ✅ Tracks **blink count per user**
- ✅ Prevents **spam with 3s cooldown**
- ✅ Provides **continuous feedback**
- ✅ Easy to **configure and test**
- ✅ **No performance impact**

This creates a more interactive and responsive user experience while maintaining security through blink-based liveness detection!

---

**Status**: ✅ Optimized
**Last Updated**: December 26, 2024
**Behavior**: Greet on each new blink (with 3s cooldown)

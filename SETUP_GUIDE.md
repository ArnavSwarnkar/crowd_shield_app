# Stampede Alert System - Complete Setup Guide

A real-time stampede risk detection system that connects a Flutter app with a local website. The system analyzes videos using ML models and sends instant alerts to connected mobile devices with phone vibration.

## 📋 System Architecture

```
┌─────────────────────────────────┐
│   Website Dashboard (HTML/JS)   │
│  - Upload videos                │
│  - Test alert button            │
│  - ML analysis integration      │
└──────────────┬──────────────────┘
               │
         HTTP/WebSocket
               │
┌──────────────▼──────────────────┐
│   Backend Server (FastAPI)      │
│  - WebSocket server             │
│  - Video processing             │
│  - ML model inference           │
│  - Alert broadcasting           │
└──────────────┬──────────────────┘
               │
         WebSocket
               │
┌──────────────▼──────────────────┐
│   Flutter Mobile App            │
│  - Real-time alerts             │
│  - Phone vibration              │
│  - Alert history logging        │
│  - Server configuration         │
└─────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Flutter App Setup

#### Prerequisites
- Flutter 3.7+ installed
- Android SDK or iOS development setup
- Dart SDK 3.7+

#### Installation Steps

```bash
# Navigate to the project directory
cd c:\flutter_practice\my_app

# Install dependencies
flutter pub get

# Run the app on your device/emulator
flutter run
```

#### Platform-Specific Configuration

**Android (android/app/src/main/AndroidManifest.xml):**
```xml
<!-- Add vibration permission -->
<uses-permission android:name="android.permission.VIBRATE" />
```

**iOS (ios/Runner/Info.plist):**
```xml
<!-- Already supported, no additional configuration needed -->
```

### 2. Backend Server Setup

#### Prerequisites
- Python 3.8+
- pip or conda

#### Installation Steps

```bash
# Navigate to project directory
cd c:\flutter_practice\my_app

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/Scripts/activate  # On Windows

# Install dependencies
pip install fastapi uvicorn python-multipart

# Run the server
python backend_server.py
```

The server will start at `http://localhost:8000`

**API Documentation available at:** `http://localhost:8000/docs`

### 3. Website Dashboard Setup

#### Using with Local Server
1. Open `website_dashboard.html` in any modern web browser
2. The dashboard will automatically connect to the local backend server
3. You should see "Connected" status and a number of connected devices

#### Using with Different Server
If your backend is on a different machine:
1. Edit `website_dashboard.html`
2. Find the line: `const API_URL = 'http://localhost:8000';`
3. Change to your server's IP/URL: `const API_URL = 'http://192.168.1.100:8000';`

## 📱 Using the Flutter App

### Configuring Server Connection

1. **Open the app** on your mobile device
2. **Tap the settings icon** (⚙️) in the top right
3. **Enter the server URL:**
   - Local network: `ws://192.168.x.x:8000/ws` (replace with your computer's IP)
   - Localhost: `ws://localhost:8000/ws` (if testing on emulator)

### Monitoring Alerts

- **Status Bar:** Shows connection status (green = connected, red = disconnected)
- **Alert History:** All received alerts appear with timestamp and risk level
- **Vibration:** Phone vibrates 3 times when alert is received
- **Notifications:** SnackBar notification at top of screen

## 🌐 Using the Website Dashboard

### Features

1. **Server Status**
   - Shows real-time connection status
   - Displays number of connected mobile devices
   - Auto-refreshes every 5 seconds

2. **Video Upload**
   - Drag and drop video files
   - Supports: MP4, AVI, MOV, MKV
   - Progress bar during upload
   - Automatic ML analysis

3. **Test Alerts**
   - Send test alerts without uploading video
   - Two risk levels: HIGH and MEDIUM
   - Useful for testing app behavior

4. **Alert History**
   - Real-time log of all sent alerts
   - Shows timestamp and risk level
   - Last 20 alerts visible

5. **Statistics**
   - Connected Devices count
   - Total Alerts sent
   - Total Videos analyzed

### Test the System

1. **Start Backend Server:**
   ```bash
   python backend_server.py
   ```

2. **Open Website Dashboard:**
   - Click `website_dashboard.html` to open in browser

3. **Connect Flutter App:**
   - Configure server URL in app settings
   - Check "Connected" status

4. **Send Test Alert:**
   - Click "Test Alert (HIGH)" button on website
   - App should vibrate immediately
   - Alert appears in app's history

5. **Upload Video (Demo):**
   - Click upload area and select a video
   - Server randomly detects risk (for demo purposes)
   - Alert may be sent based on analysis

## 🤖 ML Model Integration

The current backend has placeholder ML analysis. To integrate real ML models:

### Example: Integration with TensorFlow/PyTorch

```python
# In backend_server.py, replace the analyze_video function:

import cv2
import numpy as np
from tensorflow.keras.models import load_model

# Load your pre-trained model
model = load_model('stampede_detection_model.h5')

async def analyze_video(file_path: Path) -> bool:
    """Analyze video with real ML model"""
    cap = cv2.VideoCapture(str(file_path))
    
    high_risk_frames = 0
    total_frames = 0
    threshold = 0.7  # Risk threshold
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Preprocess frame
        frame_resized = cv2.resize(frame, (224, 224))
        frame_normalized = frame_resized / 255.0
        
        # Predict
        prediction = model.predict(np.expand_dims(frame_normalized, 0))[0][0]
        
        if prediction > threshold:
            high_risk_frames += 1
        
        total_frames += 1
    
    cap.release()
    
    # Consider high risk if >30% of frames are high risk
    risk_detected = (high_risk_frames / total_frames) > 0.3 if total_frames > 0 else False
    
    logger.info(f"Video analysis: {file_path.name}")
    logger.info(f"  Total frames: {total_frames}")
    logger.info(f"  High risk frames: {high_risk_frames}")
    logger.info(f"  Risk detected: {risk_detected}")
    
    return risk_detected
```

## 🔧 Configuration

### Backend Server Configuration

Edit `backend_server.py`:

```python
# Change port
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)  # Change port here

# Adjust upload directory
UPLOAD_DIR = Path("uploads")  # Change upload directory

# Modify vibration pattern (app side)
await Vibration.vibrate(
    pattern: [0, 200, 100, 200, 100, 200],  # [delay, vibrate, delay, vibrate, ...]
    intensities: [0, 255, 0, 255, 0, 255],  # Vibration intensity
)
```

### App Configuration

Edit `lib/main.dart`:

```dart
// Default server URL
String _serverUrl = 'ws://localhost:8000/ws';

// Alert history limit
if (_alerts.length > 50) {
    _alerts.removeLast();  // Adjust 50 to your preference
}

// Vibration pattern customization
await Vibration.vibrate(
    pattern: [0, 200, 100, 200, 100, 200],  // Customize pattern
    intensities: [0, 255, 0, 255, 0, 255],  // Customize intensity
);
```

## 🚨 Alert Message Format

The app expects alerts in this JSON format:

```json
{
    "risk_level": "HIGH",
    "message": "Stampede risk detected in video",
    "duration": "5 minutes",
    "timestamp": "2026-05-02T10:30:00"
}
```

**Fields:**
- `risk_level`: "HIGH", "MEDIUM", or "LOW"
- `message`: Alert description
- `duration`: How long the risk persists
- `timestamp`: ISO format timestamp (optional)

## 📡 WebSocket Communication

### Connection
- **URL:** `ws://localhost:8000/ws`
- **Message Format:** JSON

### Example: Custom Alert Sending

```python
# From external script
import websocket
import json

ws = websocket.create_connection("ws://localhost:8000/ws")

alert = {
    "risk_level": "HIGH",
    "message": "Crowd density spike detected!",
    "duration": "3 minutes"
}

ws.send(json.dumps(alert))
ws.close()
```

## 🛠️ Troubleshooting

### App Can't Connect to Server

1. **Check server is running:**
   ```bash
   curl http://localhost:8000/status
   ```

2. **Verify URL format:**
   - Use `ws://` not `http://` for WebSocket
   - Include `/ws` endpoint

3. **Check firewall:**
   - Allow connections on port 8000
   - Check network settings

4. **For network testing:**
   ```bash
   # Get your computer's IP
   ipconfig (Windows)
   ifconfig (Mac/Linux)
   
   # Use IP in app: ws://192.168.x.x:8000/ws
   ```

### Vibration Not Working

1. **Android:** Add permission to `AndroidManifest.xml`
2. **iOS:** iOS 13+ required
3. **Test:** Use test alert button on website

### Video Upload Fails

1. **Check file format:** MP4, AVI, MOV, or MKV
2. **Check file size:** Keep under 100MB for testing
3. **Check server logs:** Look for error messages

### Low Alert Delay

The system uses WebSocket for real-time communication with minimal latency (typically <100ms).

## 📝 API Reference

### Endpoints

**WebSocket:**
```
ws://localhost:8000/ws
```
- Real-time alert delivery
- Bidirectional communication

**Upload Video:**
```
POST /upload-video
Content-Type: multipart/form-data

- Parameter: file (video file)
- Response: {"status": "success", "risk_detected": bool}
```

**Send Test Alert:**
```
POST /test-alert?risk_level=HIGH&duration=5%20minutes

- Response: {"status": "success", "message": "Alert sent to X clients"}
```

**Server Status:**
```
GET /status

- Response: {"status": "running", "connected_clients": 5, "timestamp": "..."}
```

## 🔐 Security Considerations

For production deployment:

1. **Use HTTPS/WSS** (secure WebSocket)
2. **Add authentication** to API endpoints
3. **Validate file uploads** - check file types and sizes
4. **Rate limiting** - prevent abuse
5. **CORS configuration** - restrict origins
6. **Error handling** - don't expose sensitive info

Example:
```python
# In backend_server.py
from fastapi.security import HTTPBearer
from fastapi import Depends

security = HTTPBearer()

@app.post("/upload-video")
async def upload_video(file: UploadFile, credentials: HTTPAuthCredentials = Depends(security)):
    # Validate credentials
    ...
```

## 📦 Project Structure

```
my_app/
├── lib/
│   └── main.dart                 # Flutter app
├── android/                      # Android configuration
├── ios/                          # iOS configuration
├── pubspec.yaml                  # Flutter dependencies
├── backend_server.py             # FastAPI backend
├── website_dashboard.html        # Web interface
├── uploads/                      # Video upload directory (created at runtime)
└── README.md                     # This file
```

## 🤝 Next Steps

1. **Integrate ML Model:** Replace placeholder analysis with real model
2. **Database:** Add PostgreSQL/MongoDB for persistent alert history
3. **User Management:** Add user authentication
4. **Admin Dashboard:** Create admin panel for system monitoring
5. **Push Notifications:** Add FCM/APNs for background alerts
6. **Video Processing Queue:** Use Celery for async video processing

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs in terminal/console
3. Check browser developer console (F12) on website
4. Enable debug logging in app

## 📄 License

This project is provided as-is for educational and development purposes.

---

**Last Updated:** May 2, 2026
**Version:** 1.0.0

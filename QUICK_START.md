# 🚀 Stampede Alert System - Quick Start Guide

Complete real-time stampede detection system with Flutter app and web dashboard.

## 📦 What's Included

### 1. **Flutter Mobile App** (`lib/main.dart`)
- Real-time alert reception via WebSocket
- Phone vibration on alert
- Server URL configuration
- Alert history logging
- Connection status monitoring

### 2. **Backend Server** (`backend_server.py`)
- FastAPI WebSocket server
- Video upload & analysis endpoint
- Test alert broadcasting
- Real-time client management
- Ready for ML model integration

### 3. **Web Dashboard** (`website_dashboard.html`)
- Video upload interface
- Real-time server status
- Test alert buttons
- Alert history log
- Connected device statistics

### 4. **ML Integration Examples** (`ml_integration_examples.py`)
- YOLOv8 crowd detection
- Optical flow motion analysis
- TensorFlow custom models
- Real-time stream processing
- Ensemble methods

## ⚡ 5-Minute Quick Start

### Step 1: Install Backend (Python)
```bash
cd c:\flutter_practice\my_app
pip install -r requirements.txt
python backend_server.py
```
✅ Server runs on `http://localhost:8000`

### Step 2: Connect Flutter App
```bash
cd c:\flutter_practice\my_app
flutter pub get
flutter run
```

In the app:
1. Tap settings icon (⚙️)
2. Enter: `ws://localhost:8000/ws` (or your computer's IP for network)
3. Save

### Step 3: Open Web Dashboard
1. Open `website_dashboard.html` in browser
2. You should see "Connected" status
3. Click "Test Alert (HIGH)"
4. Watch your phone vibrate! 📱

## 🎯 How It Works

```
┌─────────────────────────────────────────────────────────┐
│  Website Dashboard                                      │
│  - Upload video                                         │
│  - Click "Test Alert"                                   │
└──────────────┬──────────────────────────────────────────┘
               │ HTTP/WebSocket
               ▼
┌─────────────────────────────────────────────────────────┐
│  Backend Server (FastAPI)                               │
│  - Receives uploads                                     │
│  - Analyzes with ML                                     │
│  - Broadcasts alerts via WebSocket                      │
└──────────────┬──────────────────────────────────────────┘
               │ WebSocket
               ▼
┌─────────────────────────────────────────────────────────┐
│  Flutter App                                            │
│  - Receives alert                                       │
│  - Vibrates phone                                       │
│  - Displays notification                                │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Configuration

### Change Server Address
**In Flutter App:**
- Settings → Enter server URL

**In Web Dashboard:**
- Edit line 1 in `<script>`: `const API_URL = 'http://your-server:8000';`

### Change Port
**In Backend:**
```python
# Last line of backend_server.py
uvicorn.run(app, host="0.0.0.0", port=9000)  # Change 8000 to 9000
```

## 🧪 Testing Features

### Test 1: Website to App Connection
1. Open Web Dashboard
2. Check "Connected Devices" count
3. Should show 1+ if app is connected

### Test 2: Alert Delivery
1. Click "Test Alert (HIGH)"
2. App should vibrate
3. Alert appears in app history

### Test 3: Video Analysis
1. Download a sample crowd video
2. Upload to website
3. Server analyzes (2-3 seconds)
4. Alert sent if risk detected

## 📱 Mobile Device Testing

### For Local Network Testing:

1. **Find your computer's IP:**
   ```bash
   ipconfig  # Windows
   ifconfig  # Mac/Linux
   ```
   Example: `192.168.1.100`

2. **In Flutter App Settings:**
   - Enter: `ws://192.168.1.100:8000/ws`

3. **In Web Dashboard:**
   - Change `API_URL` to `http://192.168.1.100:8000`

## 📋 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/ws` | WebSocket | Real-time alerts |
| `/upload-video` | POST | Upload & analyze video |
| `/test-alert` | POST | Send test alert |
| `/status` | GET | Server status & client count |
| `/docs` | GET | Interactive API documentation |

## 🎨 Customization

### Change Vibration Pattern
In `lib/main.dart`, modify:
```dart
await Vibration.vibrate(
    pattern: [0, 200, 100, 200, 100, 200],  // Vibration pattern
    intensities: [0, 255, 0, 255, 0, 255],  // Vibration strength
);
```

### Change Alert Colors
In `lib/main.dart`:
- Red theme: `Colors.red` → your color
- Status colors: `Colors.green/orange/red`

### Modify Alert History Limit
In `lib/main.dart`:
```dart
if (_alerts.length > 50) {  // Change 50 to your preference
    _alerts.removeLast();
}
```

## 🤖 Adding Real ML Models

### Quick Integration (YOLOv8):

1. Install YOLO:
   ```bash
   pip install ultralytics opencv-python
   ```

2. Replace `analyze_video()` in `backend_server.py`:
   ```python
   from ml_integration_examples import analyze_video_yolo
   
   # In upload endpoint:
   risk_detected = await analyze_video_yolo(file_path)
   ```

See `ml_integration_examples.py` for more options!

## ⚠️ Common Issues

### App Won't Connect
- ✅ Check backend is running: `http://localhost:8000/status`
- ✅ Verify WebSocket URL format: `ws://` not `http://`
- ✅ Check firewall allows port 8000

### Vibration Not Working
- ✅ Android: Check vibrate permission in manifest
- ✅ iOS: Requires iOS 13+
- ✅ Test device: Some emulators don't support vibration

### Website Shows "Server Connection Failed"
- ✅ Ensure backend is running
- ✅ Check if using different port (update API_URL)
- ✅ Try `http://localhost:8000/status` in browser

## 📚 File Structure

```
my_app/
├── lib/main.dart                    # Flutter app (ready to use)
├── android/                         # Android config
├── ios/                            # iOS config  
├── pubspec.yaml                    # Flutter dependencies ✨ Updated
├── backend_server.py               # FastAPI server ✨ New
├── website_dashboard.html          # Web UI ✨ New
├── ml_integration_examples.py      # ML examples ✨ New
├── requirements.txt                # Python dependencies ✨ New
├── SETUP_GUIDE.md                 # Detailed setup guide ✨ New
└── QUICK_START.md                 # This file ✨ New
```

## 🚀 Next Steps

1. **Test the system** with test alerts first
2. **Integrate real ML model** using examples
3. **Deploy to server** for production use
4. **Add user authentication** for security
5. **Set up database** for alert history

## 💡 Tips

- **First time?** Start with test alerts (no ML needed)
- **Want ML?** Copy examples from `ml_integration_examples.py`
- **Need help?** Check `SETUP_GUIDE.md` for detailed info
- **Offline testing?** Works great for local network

## 🎓 Learning Resources

- Flutter: https://flutter.dev/docs
- WebSocket: https://websockets.readthedocs.io/
- FastAPI: https://fastapi.tiangolo.com/
- YOLOv8: https://docs.ultralytics.com/

---

**Ready to test?** Start with Step 1 above! 🎉

Questions? Check `SETUP_GUIDE.md` for detailed information.

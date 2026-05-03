"""
Stampede Alert System - WebSocket Server
This is an example backend server that accepts video uploads,
analyzes them with ML models, and sends alerts to connected clients.
"""

from fastapi import FastAPI, WebSocket, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
import uvicorn
from typing import Set

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Stampede Alert System")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store connected WebSocket clients
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"Client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
                logger.info(f"Alert sent to client: {message}")
            except Exception as e:
                logger.error(f"Error sending message: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)


manager = ConnectionManager()

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for client connections"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            logger.info(f"Received from client: {data}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)


@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...)):
    """
    Upload a video file and analyze it for stampede risk.
    In a real implementation, this would:
    1. Save the video
    2. Process it with ML model
    3. Detect stampede risk
    4. Send alerts if risk is high
    """
    try:
        if not file.filename.endswith(('.mp4', '.avi', '.mov', '.mkv')):
            raise HTTPException(status_code=400, detail="Invalid video format")
        
        # Save the uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"Video uploaded: {file.filename}")
        
        # Simulate ML analysis
        # In a real system, you would process the video here
        risk_detected = await analyze_video(file_path)
        
        if risk_detected:
            # Send alert to all connected clients
            alert_message = {
                "risk_level": "HIGH",
                "message": f"High stampede risk detected in video: {file.filename}",
                "duration": "5 minutes",
                "timestamp": datetime.now().isoformat()
            }
            await manager.broadcast(alert_message)
        
        return {
            "status": "success",
            "filename": file.filename,
            "risk_detected": risk_detected
        }
    
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test-alert")
async def test_alert(risk_level: str = "HIGH", duration: str = "3 minutes"):
    """
    Test endpoint to send a test alert to all connected clients.
    Useful for testing the app without uploading real videos.
    """
    try:
        alert_message = {
            "risk_level": risk_level,
            "message": f"⚠️ TEST ALERT: Stampede risk detected ({risk_level})",
            "duration": duration,
            "timestamp": datetime.now().isoformat()
        }
        
        await manager.broadcast(alert_message)
        
        return {
            "status": "success",
            "message": f"Test alert sent to {len(manager.active_connections)} connected clients"
        }
    except Exception as e:
        logger.error(f"Test alert error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
async def status():
    """Get server status and connected clients count"""
    return {
        "status": "running",
        "connected_clients": len(manager.active_connections),
        "timestamp": datetime.now().isoformat()
    }


async def analyze_video(file_path: Path) -> bool:
    """
    Placeholder for ML model analysis.
    In a real implementation, this would:
    1. Extract frames from video
    2. Run stampede detection ML model
    3. Analyze crowd density, movement patterns, etc.
    4. Return True if high risk detected
    
    For now, we'll randomly return True/False for demo purposes.
    """
    import random
    
    # Simulate processing time
    await asyncio.sleep(2)
    
    # For demo, randomly detect risk
    # In production, use actual ML model
    risk_detected = random.choice([True, False])
    
    logger.info(f"Video analysis: {file_path.name} - Risk: {risk_detected}")
    
    return risk_detected


@app.get("/")
async def root():
    """API documentation"""
    return {
        "name": "Stampede Alert System API",
        "version": "1.0.0",
        "endpoints": {
            "websocket": "ws://localhost:8000/ws - Connect to receive real-time alerts",
            "upload": "POST /upload-video - Upload video for analysis",
            "test": "POST /test-alert - Send test alert",
            "status": "GET /status - Get server status"
        },
        "instructions": {
            "1": "Connect your Flutter app to ws://localhost:8000/ws",
            "2": "Upload a video or click test button on the website",
            "3": "App will vibrate and display alert when high risk is detected"
        }
    }


if __name__ == "__main__":
    print("=" * 60)
    print("Stampede Alert System - Backend Server")
    print("=" * 60)
    print("\nServer starting on http://localhost:8000")
    print("\nEndpoints:")
    print("  WebSocket: ws://localhost:8000/ws")
    print("  Upload Video: POST http://localhost:8000/upload-video")
    print("  Test Alert: POST http://localhost:8000/test-alert")
    print("  Status: GET http://localhost:8000/status")
    print("\nAPI Docs: http://localhost:8000/docs")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)

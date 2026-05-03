"""
Advanced ML Integration Examples for Stampede Detection
This file contains real-world examples for integrating ML models
"""

# Example 1: Using YOLOv8 for Crowd Detection
# pip install ultralytics opencv-python

from ultralytics import YOLO
import cv2
import numpy as np
from pathlib import Path

async def analyze_video_yolo(file_path: Path, confidence_threshold=0.5) -> bool:
    """
    Analyze video using YOLOv8 for person detection
    Returns True if crowd density is high (potential stampede risk)
    """
    model = YOLO('yolov8m.pt')  # Medium model, good balance of speed/accuracy
    
    cap = cv2.VideoCapture(str(file_path))
    
    total_frames = 0
    high_density_frames = 0
    frame_skip = 5  # Analyze every 5th frame for speed
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        total_frames += 1
        if total_frames % frame_skip != 0:
            continue
        
        # Run detection
        results = model(frame, conf=confidence_threshold, verbose=False)
        
        # Count persons detected
        person_count = 0
        for r in results:
            if r.boxes is not None:
                for box in r.boxes:
                    if int(box.cls) == 0:  # Class 0 is 'person' in COCO
                        person_count += 1
        
        # Calculate density (persons per frame area)
        frame_area = frame.shape[0] * frame.shape[1]
        density = person_count / (frame_area / 1000)  # Normalize to frame area
        
        # High risk if density > threshold
        # Adjust threshold based on your requirements
        if density > 0.5:  # Persons per 1000 pixels
            high_density_frames += 1
        
        # Print progress
        print(f"Frame {total_frames}: {person_count} persons detected, density: {density:.2f}")
    
    cap.release()
    
    # High risk if >30% of analyzed frames have high density
    if total_frames == 0:
        return False
    
    risk_ratio = high_density_frames / (total_frames // frame_skip)
    print(f"Risk ratio: {risk_ratio:.2%}")
    
    return risk_ratio > 0.3


# Example 2: Using OpenCV for Optical Flow (Motion Detection)
# pip install opencv-contrib-python

import cv2
import numpy as np

async def analyze_video_optical_flow(file_path: Path) -> bool:
    """
    Analyze video using optical flow to detect coordinated movement
    High optical flow indicates stampede-like coordinated motion
    """
    cap = cv2.VideoCapture(str(file_path))
    
    prev_gray = None
    total_frames = 0
    high_flow_frames = 0
    flow_threshold = 20  # Adjust based on testing
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        total_frames += 1
        
        # Resize for faster processing
        frame = cv2.resize(frame, (640, 480))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        if prev_gray is None:
            prev_gray = gray
            continue
        
        # Calculate optical flow
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, gray,
            None,
            0.5,    # Pyramid scale
            3,      # Pyramid levels
            15,     # Window size
            3,      # Iterations
            5,      # Poly n
            1.1,    # Poly sigma
            0
        )
        
        # Calculate magnitude and angle
        magnitude, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        
        # Average magnitude indicates movement intensity
        avg_magnitude = np.mean(magnitude)
        
        if avg_magnitude > flow_threshold:
            high_flow_frames += 1
        
        print(f"Frame {total_frames}: Optical flow magnitude: {avg_magnitude:.2f}")
        
        prev_gray = gray
    
    cap.release()
    
    if total_frames == 0:
        return False
    
    risk_ratio = high_flow_frames / total_frames
    print(f"Movement risk ratio: {risk_ratio:.2%}")
    
    return risk_ratio > 0.3


# Example 3: Combined Approach - Ensemble Method

async def analyze_video_ensemble(file_path: Path) -> bool:
    """
    Combine multiple detection methods for more accurate stampede detection
    """
    results = {
        'yolo_risk': await analyze_video_yolo(file_path),
        'optical_flow_risk': await analyze_video_optical_flow(file_path),
    }
    
    # Risk detected if at least 2 methods agree
    risk_votes = sum(1 for v in results.values() if v)
    
    return risk_votes >= 2


# Example 4: Real-time Detection (Use with WebCamera or Stream)

from fastapi import WebSocketException
import asyncio

async def analyze_stream_realtime(websocket, confidence_threshold=0.5):
    """
    Real-time analysis from video stream
    Sends alerts immediately when stampede detected
    """
    model = YOLO('yolov8m.pt')
    
    cap = cv2.VideoCapture(0)  # 0 = default camera
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Run detection
            results = model(frame, conf=confidence_threshold, verbose=False)
            
            # Count persons
            person_count = 0
            for r in results:
                if r.boxes is not None:
                    for box in r.boxes:
                        if int(box.cls) == 0:
                            person_count += 1
            
            # Calculate density
            frame_area = frame.shape[0] * frame.shape[1]
            density = person_count / (frame_area / 1000)
            
            # Send alert if high risk
            if density > 0.5:
                alert = {
                    "risk_level": "HIGH",
                    "message": f"High crowd density detected: {person_count} persons",
                    "duration": "Real-time",
                    "density": density
                }
                await websocket.send_json(alert)
            
            # Small delay to avoid overwhelming
            await asyncio.sleep(0.1)
    
    finally:
        cap.release()


# Example 5: TensorFlow Model (Custom Trained)
# pip install tensorflow opencv-python

import tensorflow as tf
from tensorflow.keras.models import load_model

async def analyze_video_tensorflow(file_path: Path, model_path: str) -> bool:
    """
    Use custom TensorFlow model trained on stampede/crowd data
    """
    model = load_model(model_path)
    
    cap = cv2.VideoCapture(str(file_path))
    
    total_frames = 0
    high_risk_frames = 0
    risk_threshold = 0.7
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        total_frames += 1
        
        # Preprocess frame
        frame_resized = cv2.resize(frame, (224, 224))
        frame_normalized = frame_resized.astype('float32') / 255.0
        frame_batch = np.expand_dims(frame_normalized, 0)
        
        # Predict
        prediction = model.predict(frame_batch, verbose=0)[0][0]
        
        if prediction > risk_threshold:
            high_risk_frames += 1
        
        print(f"Frame {total_frames}: Risk score = {prediction:.2%}")
    
    cap.release()
    
    if total_frames == 0:
        return False
    
    risk_ratio = high_risk_frames / total_frames
    print(f"Average risk: {risk_ratio:.2%}")
    
    return risk_ratio > 0.3


# Example 6: Integration with Backend Server

"""
To use these in backend_server.py, add this to the upload endpoint:

from ml_integration import analyze_video_yolo

@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...)):
    try:
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        # Use real ML analysis instead of placeholder
        risk_detected = await analyze_video_yolo(file_path)
        
        if risk_detected:
            alert_message = {
                "risk_level": "HIGH",
                "message": f"High crowd density detected in: {file.filename}",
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
        raise HTTPException(status_code=500, detail=str(e))
"""


# Hyperparameters for different scenarios

DETECTION_CONFIGS = {
    "high_security": {
        "person_density_threshold": 0.3,  # Lower = more sensitive
        "optical_flow_threshold": 10,
        "frame_analysis_ratio": 0.5,  # Analyze more frames
    },
    "balanced": {
        "person_density_threshold": 0.5,
        "optical_flow_threshold": 20,
        "frame_analysis_ratio": 0.2,
    },
    "performance": {
        "person_density_threshold": 0.7,  # Higher = less sensitive
        "optical_flow_threshold": 30,
        "frame_analysis_ratio": 0.1,  # Analyze fewer frames
    }
}


# Helper functions

def get_frame_count(video_path: str) -> int:
    """Get total number of frames in video"""
    cap = cv2.VideoCapture(video_path)
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return count


def get_video_fps(video_path: str) -> float:
    """Get frames per second of video"""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    return fps


def get_video_duration(video_path: str) -> float:
    """Get video duration in seconds"""
    frame_count = get_frame_count(video_path)
    fps = get_video_fps(video_path)
    return frame_count / fps if fps > 0 else 0


# Example usage documentation:
"""
USAGE EXAMPLES:

1. Simple crowd density detection:
   risk = await analyze_video_yolo('video.mp4')

2. Motion-based detection:
   risk = await analyze_video_optical_flow('video.mp4')

3. Ensemble method (recommended):
   risk = await analyze_video_ensemble('video.mp4')

4. Custom trained model:
   risk = await analyze_video_tensorflow('video.mp4', 'model.h5')

5. Real-time streaming:
   await analyze_stream_realtime(websocket)

PERFORMANCE TIPS:
- YOLOv8n (nano) is fastest but less accurate
- YOLOv8m (medium) is recommended for balance
- YOLOv8l (large) is most accurate but slower
- Resize frames to 640x480 for faster processing
- Skip frames to reduce processing time
- Use GPU acceleration if available
"""

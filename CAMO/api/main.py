"""
FastAPI Backend for Camouflage Detection
Integrates UNET and YOLO models for real-time detection
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import numpy as np
from PIL import Image
import io
import torch
from typing import List, Dict, Optional
import cv2

# Import model handlers
from api.models import UNetModel, YOLOModel

app = FastAPI(
    title="CamoLens Detection API",
    description="Advanced camouflage detection using UNET and YOLO",
    version="1.0.0"
)

# CORS middleware for Flask integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Flask app URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances
unet_model = None
yolo_model = None


@app.on_event("startup")
async def load_models():
    """Load UNET and YOLO models on startup"""
    global unet_model, yolo_model
    
    print("🚀 Loading models...")
    
    try:
        # Load UNET model for segmentation
        unet_model = UNetModel(
            model_path="best_camouflage_unet.pth",  # Your actual UNET model
            device="cuda" if torch.cuda.is_available() else "cpu"
        )
        print("✅ UNET model loaded successfully")
    except Exception as e:
        print(f"⚠️ UNET model loading failed: {e}")
        print(f"   Error details: {str(e)}")
        unet_model = None
    
    try:
        # Load YOLO model for object detection
        yolo_model = YOLOModel(
            model_path="best.pt",  # Your actual YOLO model
            device="cuda" if torch.cuda.is_available() else "cpu"
        )
        print("✅ YOLO model loaded successfully")
    except Exception as e:
        print(f"⚠️ YOLO model loading failed: {e}")
        print("   If you don't have a YOLO model yet, that's okay - UNET will handle detection")
        yolo_model = None
    
    if not unet_model and not yolo_model:
        print("⚠️ Warning: No models loaded. Running in demo mode.")


@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "running",
        "service": "CamoLens Detection API",
        "models": {
            "unet": "loaded" if unet_model else "not loaded",
            "yolo": "loaded" if yolo_model else "not loaded"
        },
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "models_ready": bool(unet_model or yolo_model),
        "gpu_available": torch.cuda.is_available(),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "N/A"
    }


@app.post("/detect")
async def detect_camouflage(
    file: UploadFile = File(...),
    use_unet: bool = False,
    use_yolo: bool = True,
    confidence_threshold: float = 0.25,
    image_size: int = 640
):
    """
    Detect camouflaged objects in an image
    
    Args:
        file: Image file to analyze
        use_unet: Whether to use UNET segmentation
        use_yolo: Whether to use YOLO detection
        confidence_threshold: Minimum confidence score (0-1)
        image_size: Image size for inference (e.g., 640, 1024)
    
    Returns:
        JSON with detection results
    """
    
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")
    
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read and process image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        image_np = np.array(image)
        
        detections = []
        segmentation_mask = None
        
        # UNET Segmentation (optional - can be disabled if YOLO works well)
        if use_unet and unet_model:
            print("🔍 Running UNET segmentation...")
            segmentation_mask = unet_model.predict(image_np)
            unet_detections = extract_detections_from_mask(segmentation_mask, image_np.shape)
            
            # Only add UNET detections if they don't heavily overlap with YOLO
            if len(unet_detections) > 0:
                detections.extend(unet_detections)
        
        # YOLO Detection (primary detector)
        if use_yolo and yolo_model:
            print(f"🔍 Running YOLO detection... (confidence_threshold={confidence_threshold}, image_size={image_size})")
            yolo_detections = yolo_model.predict(
                image_np, 
                confidence_threshold=confidence_threshold,
                image_size=image_size
            )
            detections.extend(yolo_detections)
        
        # Fallback to basic detection if no models loaded
        if not unet_model and not yolo_model:
            print("⚠️ Using fallback detection (demo mode)")
            detections = fallback_detection(image_np)
        
        # Remove duplicate detections (NMS)
        detections = non_max_suppression(detections)
        
        return {
            "success": True,
            "count": len(detections),
            "detections": detections,
            "image_size": {
                "width": image_np.shape[1],
                "height": image_np.shape[0]
            },
            "models_used": {
                "unet": use_unet and unet_model is not None,
                "yolo": use_yolo and yolo_model is not None
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")


@app.post("/detect_video")
async def detect_video(
    file: UploadFile = File(...),
    use_unet: bool = False,
    use_yolo: bool = True,
    confidence_threshold: float = 0.25,
    image_size: int = 640,
    frame_skip: int = 5  # Process every Nth frame
):
    """
    Detect camouflaged objects in a video
    
    Args:
        file: Video file to analyze
        use_unet: Whether to use UNET segmentation
        use_yolo: Whether to use YOLO detection
        confidence_threshold: Minimum confidence score (0-1)
        image_size: Image size for inference
        frame_skip: Process every Nth frame (e.g., 5 = process every 5th frame)
    
    Returns:
        JSON with detection results per frame
    """
    
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Check if file is a video (be lenient with content type)
    if file.content_type and not file.content_type.startswith('video/'):
        # Also accept common video file extensions
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv', '.m4v']
        if not any(file.filename.lower().endswith(ext) for ext in video_extensions):
            raise HTTPException(status_code=400, detail=f"File must be a video. Got content type: {file.content_type}")
    
    try:
        # Save video temporarily
        temp_video_path = f"temp_{file.filename}"
        contents = await file.read()
        with open(temp_video_path, 'wb') as f:
            f.write(contents)
        
        # Process video
        cap = cv2.VideoCapture(temp_video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        frame_results = []
        frame_count = 0
        processed_count = 0
        
        print(f"🎥 Processing video: {total_frames} frames at {fps} FPS")
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Skip frames
            if frame_count % frame_skip != 0:
                frame_count += 1
                continue
            
            # Convert BGR to RGB
            image_np = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            detections = []
            
            # UNET Segmentation
            if use_unet and unet_model:
                segmentation_mask = unet_model.predict(image_np)
                unet_detections = extract_detections_from_mask(segmentation_mask, image_np.shape)
                if len(unet_detections) > 0:
                    detections.extend(unet_detections)
            
            # YOLO Detection
            if use_yolo and yolo_model:
                yolo_detections = yolo_model.predict(
                    image_np, 
                    confidence_threshold=confidence_threshold,
                    image_size=image_size
                )
                detections.extend(yolo_detections)
            
            # Remove duplicates
            detections = non_max_suppression(detections)
            
            if len(detections) > 0:
                frame_results.append({
                    "frame_number": frame_count,
                    "timestamp": frame_count / fps,
                    "detections": detections,
                    "count": len(detections)
                })
            
            processed_count += 1
            frame_count += 1
        
        cap.release()
        
        # Clean up temp file
        import os
        os.remove(temp_video_path)
        
        # Calculate summary statistics
        total_detections = sum(r['count'] for r in frame_results)
        unique_classes = set()
        for r in frame_results:
            for det in r['detections']:
                unique_classes.add(det['class'])
        
        return {
            "success": True,
            "video_info": {
                "total_frames": total_frames,
                "processed_frames": processed_count,
                "fps": fps,
                "duration_seconds": total_frames / fps if fps > 0 else 0
            },
            "summary": {
                "frames_with_detections": len(frame_results),
                "total_detections": total_detections,
                "unique_classes": list(unique_classes)
            },
            "frame_results": frame_results[:100],  # Limit to first 100 frames with detections
            "models_used": {
                "unet": use_unet and unet_model is not None,
                "yolo": use_yolo and yolo_model is not None
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video detection failed: {str(e)}")


@app.post("/detect/batch")
async def detect_batch(files: List[UploadFile] = File(...)):
    """Batch detection for multiple images"""
    results = []
    
    for file in files:
        try:
            result = await detect_camouflage(file)
            results.append({
                "filename": file.filename,
                "result": result
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return {"results": results}


def extract_detections_from_mask(mask: np.ndarray, image_shape: tuple) -> List[Dict]:
    """Extract bounding boxes from UNET segmentation mask"""
    detections = []
    
    # Convert mask to binary with higher threshold to reduce false positives
    binary_mask = (mask > 0.5).astype(np.uint8) * 255
    
    # Find contours
    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    print(f"   UNET found {len(contours)} contour(s)")
    
    # Calculate image area to filter out detections that are too large
    image_area = image_shape[0] * image_shape[1]
    max_detection_area = image_area * 0.3  # Maximum 30% of image
    
    valid_detections = 0
    for i, contour in enumerate(contours):
        area = cv2.contourArea(contour)
        
        # Filter by area: not too small, not too large
        if area < 200:  # Minimum area
            continue
        if area > max_detection_area:  # Skip detections covering too much of the image
            print(f"   Skipping UNET detection {i+1}: too large ({area:.0f} > {max_detection_area:.0f})")
            continue
        
        x, y, w, h = cv2.boundingRect(contour)
        
        # Additional filter: skip if aspect ratio is too extreme
        aspect_ratio = max(w, h) / min(w, h) if min(w, h) > 0 else 0
        if aspect_ratio > 10:  # Skip very elongated detections
            continue
        
        # Calculate average confidence from mask region
        mask_region = mask[y:y+h, x:x+w]
        avg_confidence = float(np.mean(mask_region))
        max_confidence = float(np.max(mask_region))
        
        # Only keep detections with good confidence
        if avg_confidence < 0.6:
            continue
        
        valid_detections += 1
        print(f"   UNET Detection {valid_detections}: area={area:.0f}, avg_conf={avg_confidence:.2f}, max_conf={max_confidence:.2f}")
        
        detections.append({
            "id": f"unet_{valid_detections}",
            "bbox": [int(x), int(y), int(w), int(h)],
            "center": [int(x + w/2), int(y + h/2)],
            "area": float(area),
            "confidence": max_confidence,  # Use max confidence instead of average
            "class": "camouflaged_object",
            "method": "unet",
            "contour_points": len(contour)
        })
    
    print(f"   Total valid UNET detections: {len(detections)}")
    return detections


def non_max_suppression(detections: List[Dict], iou_threshold: float = 0.5) -> List[Dict]:
    """Remove overlapping detections using NMS"""
    if len(detections) <= 1:
        return detections
    
    # Sort by confidence
    detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
    
    keep = []
    for det in detections:
        # Check if this detection overlaps with any kept detection
        should_keep = True
        for kept_det in keep:
            if compute_iou(det['bbox'], kept_det['bbox']) > iou_threshold:
                should_keep = False
                break
        
        if should_keep:
            keep.append(det)
    
    return keep


def compute_iou(box1, box2):
    """Compute Intersection over Union"""
    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2
    
    # Intersection
    x_left = max(x1, x2)
    y_top = max(y1, y2)
    x_right = min(x1 + w1, x2 + w2)
    y_bottom = min(y1 + h1, y2 + h2)
    
    if x_right < x_left or y_bottom < y_top:
        return 0.0
    
    intersection = (x_right - x_left) * (y_bottom - y_top)
    
    # Union
    area1 = w1 * h1
    area2 = w2 * h2
    union = area1 + area2 - intersection
    
    return intersection / union if union > 0 else 0


def fallback_detection(image: np.ndarray) -> List[Dict]:
    """Fallback detection when models are not available (demo mode)"""
    # Simple edge detection fallback
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    
    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    detections = []
    for i, contour in enumerate(contours[:5]):  # Limit to top 5
        if cv2.contourArea(contour) < 500:
            continue
        
        x, y, w, h = cv2.boundingRect(contour)
        detections.append({
            "id": f"fallback_{i}",
            "bbox": [int(x), int(y), int(w), int(h)],
            "center": [int(x + w/2), int(y + h/2)],
            "area": float(cv2.contourArea(contour)),
            "confidence": 0.65,
            "class": "camouflage",
            "method": "fallback"
        })
    
    return detections


if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

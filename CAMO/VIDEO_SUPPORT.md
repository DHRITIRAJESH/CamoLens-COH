# Video Detection Support

## Overview
Video upload and processing capability has been added to the CamoLens detection system. Users can now upload videos and receive frame-by-frame camouflage object detection results.

## Features Added

### 1. Frontend (dashboard.html)
- **File Upload**: Changed from image-only to accept both images and videos (`accept="image/*,video/*"`)
- **Video Preview**: Added separate video preview element that displays uploaded videos
- **File Type Detection**: Automatically detects whether uploaded file is image or video
- **Loading Messages**: Different loading text for videos ("Processing video frames... This may take a while.")
- **Results Display**: New `displayVideoResults()` function shows:
  - Video information (duration, frames, FPS)
  - Detection summary (total detections, unique classes)
  - Timeline of detections with timestamps
  - Top detections per frame

### 2. Flask Backend (app.py)
- **File Type Routing**: Detects file type from form data
- **Endpoint Selection**: Routes videos to `/detect_video` endpoint, images to `/detect`
- **Timeout Adjustment**: 300 seconds for videos vs 30 seconds for images
- **Variable Naming**: Uses `media_file` for both images and videos

### 3. FastAPI Backend (api/main.py)
- **New Endpoint**: `/detect_video` for video processing
- **Frame Extraction**: Uses OpenCV to extract frames from video
- **Frame Skip**: Processes every Nth frame (default: every 5th frame) for performance
- **Batch Processing**: Runs UNET and YOLO detection on each processed frame
- **Result Aggregation**: Returns:
  - Video metadata (total frames, FPS, duration)
  - Summary statistics (frames with detections, total detections, unique classes)
  - Per-frame detection results (frame number, timestamp, detections, count)
  - Limits to first 100 frames with detections to prevent huge responses

## How It Works

### Upload Process
1. User selects a video file
2. Frontend detects it's a video (from MIME type)
3. Shows video preview
4. Changes button text to "Analyze Media"

### Detection Process
1. Flask receives video with `file_type='video'` parameter
2. Routes request to FastAPI `/detect_video` endpoint with 300s timeout
3. FastAPI saves video temporarily and opens with OpenCV
4. Processes every 5th frame (configurable):
   - Converts BGR to RGB
   - Runs UNET segmentation (if enabled)
   - Runs YOLO detection (if enabled)
   - Applies non-max suppression
   - Records frame number and timestamp
5. Returns aggregated results
6. Cleans up temporary video file

### Display Results
1. Shows video information (duration, FPS, frames)
2. Displays detection summary (total detections, unique classes)
3. Shows embedded video player with controls
4. Lists first 20 frames with detections:
   - Frame number and timestamp
   - Detection count
   - Object classes detected
   - Top 3 detections with confidence scores

## Configuration

### Frame Skip Parameter
The `frame_skip` parameter controls how many frames to process:
- `frame_skip=5` (default): Process every 5th frame
- `frame_skip=1`: Process every frame (slower, more thorough)
- `frame_skip=10`: Process every 10th frame (faster, may miss detections)

You can modify this in the FastAPI request if needed.

### Performance Considerations
- **Videos are processed frame-by-frame**, which can be slow for long videos
- **Frame skipping** reduces processing time proportionally
- **Results are limited** to first 100 frames with detections to keep response size manageable
- **Temporary files** are created and cleaned up automatically

## Supported Video Formats
Any video format supported by OpenCV:
- MP4 (recommended)
- AVI
- MOV
- MKV
- WebM

## API Parameters

### /detect_video endpoint
- `file` (required): Video file to analyze
- `use_unet` (optional, default=False): Enable UNET segmentation
- `use_yolo` (optional, default=True): Enable YOLO detection
- `confidence_threshold` (optional, default=0.25): Minimum confidence score
- `image_size` (optional, default=640): Image size for YOLO inference
- `frame_skip` (optional, default=5): Process every Nth frame

## Response Format

```json
{
  "success": true,
  "video_info": {
    "total_frames": 300,
    "processed_frames": 60,
    "fps": 30.0,
    "duration_seconds": 10.0
  },
  "summary": {
    "frames_with_detections": 45,
    "total_detections": 87,
    "unique_classes": ["camouflage_soldier", "weapon", "military_vehicle"]
  },
  "frame_results": [
    {
      "frame_number": 0,
      "timestamp": 0.0,
      "detections": [
        {
          "bbox": [100, 200, 150, 250],
          "confidence": 0.85,
          "class": "camouflage_soldier",
          "method": "yolo",
          "center": [125, 225],
          "area": 2500
        }
      ],
      "count": 1
    }
    // ... more frames
  ],
  "models_used": {
    "unet": false,
    "yolo": true
  }
}
```

## Testing

### To test video detection:
1. Start both servers:
   ```powershell
   # Terminal 1
   .\start-flask.ps1
   
   # Terminal 2
   .\start-api.ps1
   ```

2. Open http://localhost:5000 and login

3. Upload a video file containing military objects

4. Check both YOLO and/or UNET models

5. Click "Analyze Media"

6. View results showing:
   - Video information
   - Detection timeline
   - Object classes detected across frames

## Known Limitations
- Large videos may take several minutes to process
- Results limited to first 100 frames with detections
- No progress bar during processing (coming soon)
- Cannot seek to specific frames in results (coming soon)
- Video is not re-rendered with bounding boxes overlaid (coming soon)

## Future Enhancements
- [ ] Real-time progress updates during processing
- [ ] Video output with bounding boxes overlaid
- [ ] Interactive timeline to jump to specific detections
- [ ] Parallel frame processing for faster results
- [ ] Streaming video analysis
- [ ] Object tracking across frames
- [ ] Heatmap of detection frequency

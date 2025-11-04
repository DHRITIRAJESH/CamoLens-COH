# Video Detection - Error Fix Summary

## Issue
When trying to upload videos, users were getting:
```
Error: Server error: 500 INTERNAL SERVER ERROR
```

## Root Causes Identified

### 1. Strict Content Type Validation
**Problem**: The `/detect_video` endpoint was rejecting videos if the browser didn't send the exact `video/*` content type.

**Fix**: Made content type validation more lenient:
- Check if content type exists before validating
- Also accept files based on video file extensions (.mp4, .avi, .mov, etc.)
- Provide detailed error message showing what content type was received

**File**: `api/main.py` lines 208-214

### 2. Extra Parameter in Request
**Problem**: Flask was sending `file_type='video'` as a data parameter to FastAPI, but the `/detect_video` endpoint doesn't accept this parameter.

**Fix**: Removed `file_type` from data_params and only send parameters that FastAPI expects:
- `use_unet`
- `use_yolo`
- `confidence_threshold`
- `image_size`
- `frame_skip` (for videos only)

**File**: `app.py` lines 93-100

### 3. Inconsistent Response Format
**Problem**: Video responses had a different format than image responses, causing frontend confusion.

**Fix**: Updated Flask to handle video responses separately and return them with proper structure:
- Video: Returns `video_info`, `summary`, `frame_results`, `models_used`
- Image: Returns `detections`, `threats`, `count`
- Both include `success: True` flag

**File**: `app.py` lines 113-155

### 4. Poor Error Handling
**Problem**: Error messages weren't being displayed properly in the frontend.

**Fix**: Enhanced error handling in frontend:
- Try to parse error response from server
- Extract `detail` or `error` fields from JSON response
- Display actual error message instead of generic "Unknown error"
- Log detailed error to console for debugging

**File**: `templates/dashboard.html` lines 970-984

## Changes Made

### Backend (FastAPI - api/main.py)
```python
# Before:
if not file.content_type.startswith('video/'):
    raise HTTPException(status_code=400, detail="File must be a video")

# After:
if file.content_type and not file.content_type.startswith('video/'):
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv', '.m4v']
    if not any(file.filename.lower().endswith(ext) for ext in video_extensions):
        raise HTTPException(status_code=400, detail=f"File must be a video. Got content type: {file.content_type}")
```

### Middleware (Flask - app.py)
```python
# Before:
data_params = {
    'use_unet': use_unet,
    'use_yolo': use_yolo,
    'confidence_threshold': confidence_threshold,
    'image_size': image_size,
    'file_type': file_type  # ❌ This parameter doesn't exist in FastAPI
}

# After:
data_params = {
    'use_unet': use_unet,
    'use_yolo': use_yolo,
    'confidence_threshold': confidence_threshold,
    'image_size': image_size
}
if file_type == 'video':
    data_params['frame_skip'] = 5  # ✅ Add video-specific parameter
```

### Frontend (dashboard.html)
```javascript
// Before:
catch (error) {
    console.error('Detection error:', error);
    document.getElementById('detectionResults').innerHTML = 
        '<div class="detection-result" style="border-left-color: #dc3545;">⚠️ Error: ' + error.message + '</div>';
}

// After:
catch (error) {
    console.error('Detection error:', error);
    
    // Try to parse error response
    let errorMessage = error.message;
    if (error.response) {
        try {
            const errorData = await error.response.json();
            errorMessage = errorData.detail || errorData.error || error.message;
        } catch (e) {
            errorMessage = error.message;
        }
    }
    
    document.getElementById('detectionResults').innerHTML = 
        '<div class="detection-result" style="border-left-color: #dc3545;">⚠️ Error: ' + errorMessage + '</div>';
}
```

## Testing

### Both servers should now be running:
1. **FastAPI** (port 8000): `http://localhost:8000`
2. **Flask** (port 5000): `http://localhost:5000`

### To test video detection:
1. Go to http://localhost:5000
2. Login with `admin` / `password`
3. Upload a video file (MP4, AVI, MOV, etc.)
4. Select YOLO and/or UNET models
5. Click "Analyze Media"
6. Wait for processing (may take 30s-5min depending on video length)
7. View results showing:
   - Video information (duration, FPS, frames)
   - Detection summary
   - Timeline of detections with timestamps

### Expected Behavior:
✅ Video uploads should work
✅ Processing should complete without errors
✅ Results should display video information and detection timeline
✅ Error messages should be clear and specific if something fails

## Debugging Tips

If you still get errors:

1. **Check FastAPI logs** in the terminal running `uvicorn` to see actual errors
2. **Check Flask logs** to see request details
3. **Check browser console** (F12) for JavaScript errors
4. **Verify file size** - very large videos may timeout (5-minute limit)
5. **Try a smaller video** first to test functionality
6. **Check video format** - ensure it's a standard format (MP4 recommended)

## Performance Notes

- Videos process **every 5th frame** by default for speed
- Adjust `frame_skip` parameter in `app.py` line 101 to process more/fewer frames
- `frame_skip=1`: Process every frame (slower, more thorough)
- `frame_skip=10`: Process every 10th frame (faster, may miss some detections)
- Results limited to first 100 frames with detections to prevent huge responses

## Next Steps

If everything works:
- ✅ Video detection is fully functional
- ✅ Can process both images and videos
- ✅ Results display correctly for both media types

If there are still issues:
- Check the specific error message displayed
- Share the FastAPI terminal output
- Share the browser console errors

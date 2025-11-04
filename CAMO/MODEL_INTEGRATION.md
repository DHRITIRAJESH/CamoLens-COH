# 🔗 Integrating Your UNET + YOLO Models

This guide explains how to integrate your trained camouflage detection models with CamoLens.

## Architecture Overview

```
┌─────────────────┐
│   Web Browser   │
│  (Dashboard)    │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐      ┌──────────────────┐
│  Flask Server   │─────▶│  FastAPI Server  │
│  (Frontend)     │ REST │  (AI Backend)    │
│  Port: 5000     │      │  Port: 8000      │
└─────────────────┘      └────────┬─────────┘
                                  │
                         ┌────────┴────────┐
                         │                 │
                    ┌────▼────┐      ┌────▼────┐
                    │  UNET   │      │  YOLO   │
                    │  Model  │      │  Model  │
                    └─────────┘      └─────────┘
```

## 📁 Directory Structure

```
camolens/
├── api/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   └── models.py        # Model wrapper classes
├── models/              # PUT YOUR TRAINED MODELS HERE
│   ├── unet_camouflage.pth    # Your UNET model
│   └── yolo_camouflage.pt     # Your YOLO model
├── app.py              # Flask application (modified to call FastAPI)
├── requirements.txt    # Flask dependencies
├── requirements-api.txt # FastAPI + ML dependencies
├── start-api.ps1       # Script to start FastAPI
└── start-flask.ps1     # Script to start Flask
```

## 🚀 Setup Instructions

### Step 1: Install Dependencies

```powershell
# Install FastAPI and ML dependencies
pip install -r requirements-api.txt

# Install Flask dependencies (if not already done)
pip install -r requirements.txt
```

### Step 2: Add Your Trained Models

1. Create the `models` directory:
   ```powershell
   mkdir models
   ```

2. Copy your trained models:
   - **UNET model**: `models/unet_camouflage.pth`
   - **YOLO model**: `models/yolo_camouflage.pt`

### Step 3: Configure Model Loading

#### For UNET Model:

Edit `api/models.py` - `UNetModel` class:

```python
def _create_unet_architecture(self):
    # Replace with your actual UNET architecture
    from your_model_file import YourUNetClass
    model = YourUNetClass()
    return model
```

#### For YOLO Model:

If using **YOLOv8** from Ultralytics (recommended):
- No changes needed! The code already supports it.

If using **custom YOLO**:
- Update the `predict` method in `YOLOModel` class

### Step 4: Start the Servers

#### Option A: Using PowerShell Scripts (Recommended)

**Terminal 1** - Start FastAPI backend:
```powershell
.\start-api.ps1
```

**Terminal 2** - Start Flask frontend:
```powershell
.\start-flask.ps1
```

#### Option B: Manual Start

**Terminal 1** - FastAPI:
```powershell
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2** - Flask:
```powershell
python app.py
```

### Step 5: Access the Application

- **Web Interface**: http://localhost:5000
- **FastAPI Docs**: http://localhost:8000/docs (Swagger UI)
- **API Health Check**: http://localhost:8000/health

## 🔧 Model Integration Details

### UNET Integration

Your UNET model should:
- Accept RGB images as input
- Output segmentation masks
- Return masks with values between 0 and 1

Example model output:
```python
# Input: RGB image (H, W, 3)
# Output: Binary mask (H, W) with values [0, 1]
```

### YOLO Integration

Your YOLO model should:
- Detect camouflaged objects
- Return bounding boxes and confidence scores

Supported formats:
1. **Ultralytics YOLOv8**: `.pt` file (auto-detected)
2. **Custom PyTorch model**: Implement custom prediction logic

## 📝 API Endpoints

### FastAPI Backend (Port 8000)

#### `POST /detect`
Detect camouflaged objects in an image.

**Request:**
```bash
curl -X POST "http://localhost:8000/detect" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@image.jpg" \
  -F "use_unet=true" \
  -F "use_yolo=true" \
  -F "confidence_threshold=0.5"
```

**Response:**
```json
{
  "success": true,
  "count": 3,
  "detections": [
    {
      "id": "yolo_0",
      "bbox": [100, 150, 200, 180],
      "center": [200, 240],
      "confidence": 0.89,
      "class": "camouflage",
      "method": "yolo"
    }
  ],
  "models_used": {
    "unet": true,
    "yolo": true
  }
}
```

#### `GET /health`
Check if models are loaded and ready.

## 🎯 How It Works

1. **User uploads image** through web interface
2. **Flask receives request** at `/detect` endpoint
3. **Flask forwards image** to FastAPI at `http://localhost:8000/detect`
4. **FastAPI runs inference:**
   - UNET generates segmentation mask
   - YOLO detects bounding boxes
   - Results are merged using NMS
5. **Flask processes results:**
   - Analyzes threats
   - Returns to frontend
6. **Dashboard displays:**
   - Detected objects
   - Threat levels
   - Drone simulation

## 🔄 Fallback Mode

If FastAPI is not running:
- Flask automatically uses basic edge detection
- System continues to work (with reduced accuracy)
- Useful for development/testing

## ⚙️ Configuration

### Model Paths
Edit `api/models.py`:
```python
# UNetModel.__init__()
model_path="models/unet_camouflage.pth"  # Your UNET path

# YOLOModel.__init__()
model_path="models/yolo_camouflage.pt"   # Your YOLO path
```

### Input Size
Adjust UNET input size in `api/models.py`:
```python
self.input_size = (512, 512)  # Match your training size
```

### Device Selection
Models automatically use GPU if available:
```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

## 🐛 Troubleshooting

### Models Not Loading
```
⚠️ UNET model loading failed: [Error]
```
**Solution:**
- Check model file exists at correct path
- Verify model architecture matches saved checkpoint
- Check PyTorch version compatibility

### FastAPI Connection Failed
```
FastAPI connection failed. Using fallback detector.
```
**Solution:**
- Make sure FastAPI is running: `.\start-api.ps1`
- Check port 8000 is not in use
- Verify URL in Flask app: `FASTAPI_URL = 'http://localhost:8000'`

### GPU Out of Memory
```
RuntimeError: CUDA out of memory
```
**Solution:**
- Reduce batch size
- Process images at lower resolution
- Use CPU: Set `device="cpu"` in models.py

## 📊 Performance Tips

1. **GPU Acceleration**: Ensure CUDA is properly installed
2. **Model Optimization**: Use TorchScript or ONNX for faster inference
3. **Batch Processing**: Process multiple images together
4. **Caching**: Cache model in memory (already implemented)

## 🔐 Production Deployment

For production:
1. Change `SECRET_KEY` in app.py
2. Set `DEBUG = False`
3. Use production WSGI server (gunicorn)
4. Configure CORS properly in FastAPI
5. Add authentication/rate limiting
6. Use HTTPS

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Ultralytics YOLOv8](https://docs.ultralytics.com/)
- [PyTorch Documentation](https://pytorch.org/docs/)

## 🤝 Need Help?

If you encounter issues:
1. Check FastAPI logs in terminal 1
2. Check Flask logs in terminal 2
3. Visit http://localhost:8000/docs for API testing
4. Enable debug mode for detailed error messages

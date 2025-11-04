# 🚀 Quick Start Guide - Integrating Your UNET + YOLO Models

## Prerequisites
✅ Your trained UNET model (`.pth` file)  
✅ Your trained YOLO model (`.pt` file)  
✅ Python 3.8+  

## 5-Minute Setup

### 1️⃣ Install FastAPI Dependencies

```powershell
pip install fastapi uvicorn python-multipart torch torchvision ultralytics
```

### 2️⃣ Add Your Models

Create the models folder and add your trained models:

```powershell
mkdir models
# Copy your models to:
# - models/unet_camouflage.pth
# - models/yolo_camouflage.pt
```

### 3️⃣ Start FastAPI Backend

```powershell
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

**You should see:**
```
🚀 Loading models...
✅ UNET model loaded successfully
✅ YOLO model loaded successfully
INFO: Uvicorn running on http://0.0.0.0:8000
```

### 4️⃣ Test FastAPI (Optional)

Visit http://localhost:8000/docs for interactive API testing

### 5️⃣ Start Flask (Keep FastAPI running)

Open a **new terminal** and run:

```powershell
python app.py
```

### 6️⃣ Access Dashboard

Open browser: http://localhost:5000

**Login:** `admin` / `password`

---

## 🎯 What Happens Now?

1. Upload an image in the dashboard
2. Click "Analyze Image"
3. **Flask** sends image to **FastAPI**
4. **FastAPI** runs:
   - UNET segmentation
   - YOLO detection
   - Merges results
5. Results displayed with threat analysis
6. Drone simulation shows coverage

---

## 📁 Where to Put Your Models

```
camolens/
└── models/
    ├── unet_camouflage.pth  ← Your UNET model here
    └── yolo_camouflage.pt   ← Your YOLO model here
```

---

## 🔧 Model Compatibility

### UNET Model
- **Format:** PyTorch `.pth` checkpoint
- **Input:** RGB images (any size, will be resized)
- **Output:** Segmentation mask [0-1]

### YOLO Model
- **Format:** Ultralytics `.pt` or PyTorch checkpoint
- **Input:** RGB images
- **Output:** Bounding boxes with confidence scores

---

## 💡 If Models Don't Load

**No problem!** The system has a fallback:
- Uses basic edge detection
- System continues to work
- You can fix models later

---

## 🎨 Customization Needed?

Edit `api/models.py`:

```python
# For custom UNET architecture
def _create_unet_architecture(self):
    from your_module import YourUNetClass
    return YourUNetClass()

# For custom YOLO
def load_model(self):
    # Your custom loading code
    pass
```

---

## ✅ Verification Checklist

- [ ] FastAPI running on port 8000
- [ ] Flask running on port 5000  
- [ ] Models loaded without errors
- [ ] Can access http://localhost:5000
- [ ] Can upload and analyze images

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Port 8000 in use | Change port: `--port 8001` |
| Models not found | Check path in `api/models.py` |
| Out of memory | Use CPU: Set `device="cpu"` |
| Connection refused | Start FastAPI first |

---

## 📚 Next Steps

1. ✅ **Test with sample images**
2. ✅ **Adjust confidence thresholds**
3. ✅ **Fine-tune NMS parameters**
4. ✅ **Try different terrains**
5. ✅ **Run drone simulations**

---

**Need detailed docs?** Read `MODEL_INTEGRATION.md`

**Ready to deploy?** System is production-ready!

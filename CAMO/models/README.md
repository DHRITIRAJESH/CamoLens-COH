# Model Directory

Place your trained models here:

## Required Models

### 1. UNET Segmentation Model
- **File name:** `unet_camouflage.pth`
- **Format:** PyTorch checkpoint (.pth or .pt)
- **Purpose:** Semantic segmentation of camouflaged objects
- **Expected input:** RGB images (any size, will be resized to 512x512)
- **Expected output:** Binary segmentation mask [0, 1]

### 2. YOLO Detection Model  
- **File name:** `yolo_camouflage.pt`
- **Format:** Ultralytics YOLOv8 model (.pt) or PyTorch checkpoint
- **Purpose:** Object detection with bounding boxes
- **Expected input:** RGB images
- **Expected output:** Bounding boxes with confidence scores

## Example Structure

```
models/
├── unet_camouflage.pth     # Your UNET model (place here)
├── yolo_camouflage.pt      # Your YOLO model (place here)
└── README.md               # This file
```

## Model Specifications

### UNET Model Format

If your model is a state dict:
```python
{
    'model_state_dict': {...},
    'optimizer_state_dict': {...},  # optional
    'epoch': 50,                     # optional
    'loss': 0.123                    # optional
}
```

If your model is the full model object:
```python
torch.save(model, 'unet_camouflage.pth')
```

### YOLO Model Format

YOLOv8 from Ultralytics:
```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
# ... train your model ...
model.save('yolo_camouflage.pt')
```

Custom YOLO:
```python
torch.save(model, 'yolo_camouflage.pt')
```

## Testing Your Models

After placing models here, test with:

```powershell
cd ..
python test_integration.py
```

## Model Sizes

Typical model sizes:
- **UNET:** 50-200 MB
- **YOLO:** 10-100 MB

If your models are larger, make sure you have enough disk space.

## GPU Requirements

- **Minimum:** 4GB VRAM for inference
- **Recommended:** 8GB+ VRAM
- **CPU Fallback:** Available (slower)

## Need Help?

Read the integration guide: `../MODEL_INTEGRATION.md`

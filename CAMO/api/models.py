"""
Model wrapper classes for UNET and YOLO
"""

import torch
import torch.nn as nn
import numpy as np
from typing import List, Dict, Optional
import cv2


class UNetModel:
    """Wrapper for UNET segmentation model"""
    
    def __init__(self, model_path: str, device: str = "cpu"):
        self.device = device
        self.model_path = model_path
        self.model = None
        self.input_size = (512, 512)  # Adjust to your model's input size
        
        try:
            self.load_model()
        except Exception as e:
            print(f"Failed to load UNET model: {e}")
    
    def load_model(self):
        """Load the UNET model from checkpoint"""
        try:
            print(f"📂 Loading UNET model from: {self.model_path}")
            checkpoint = torch.load(self.model_path, map_location=self.device)
            
            # Handle different checkpoint formats
            if isinstance(checkpoint, dict):
                print("   Checkpoint is a dictionary")
                
                # Try different common keys
                if 'model_state_dict' in checkpoint:
                    print("   Found 'model_state_dict' key")
                    state_dict = checkpoint['model_state_dict']
                    self.model = self._create_unet_architecture()
                    self.model.load_state_dict(state_dict)
                elif 'state_dict' in checkpoint:
                    print("   Found 'state_dict' key")
                    state_dict = checkpoint['state_dict']
                    self.model = self._create_unet_architecture()
                    self.model.load_state_dict(state_dict)
                elif 'model' in checkpoint:
                    print("   Found 'model' key")
                    self.model = checkpoint['model']
                else:
                    # Assume the dict itself is the state_dict
                    print("   Assuming checkpoint is the state_dict")
                    self.model = self._create_unet_architecture()
                    self.model.load_state_dict(checkpoint)
            else:
                # The checkpoint is the model itself
                print("   Checkpoint is a model object")
                self.model = checkpoint
            
            self.model.to(self.device)
            self.model.eval()
            print(f"✅ UNET model loaded successfully on {self.device}")
            
        except FileNotFoundError:
            print(f"⚠️ Model file not found: {self.model_path}")
            raise
        except Exception as e:
            print(f"⚠️ Error loading UNET model: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def _create_unet_architecture(self):
        """
        Create UNET architecture
        This creates a standard UNET - modify if your architecture is different
        """
        try:
            # Try custom UNET first (matches your model structure)
            print("   Using custom UNET architecture (4-channel input)")
            return SimpleUNet(in_channels=4, out_channels=1)
            
        except Exception as e:
            print(f"   Error creating UNET architecture: {e}")
            raise
    
    def predict(self, image: np.ndarray) -> np.ndarray:
        """Run UNET prediction"""
        if self.model is None:
            raise Exception("Model not loaded")
        
        try:
            original_shape = image.shape[:2]
            
            # Preprocess image
            image_resized = cv2.resize(image, self.input_size)
            image_normalized = image_resized.astype(np.float32) / 255.0
            
            # Add alpha channel (4th channel) for 4-channel input
            alpha_channel = np.ones((image_normalized.shape[0], image_normalized.shape[1], 1), dtype=np.float32)
            image_4ch = np.concatenate([image_normalized, alpha_channel], axis=2)
            
            # Convert to tensor [B, C, H, W]
            input_tensor = torch.from_numpy(image_4ch).permute(2, 0, 1).unsqueeze(0).to(self.device)
            
            # Inference
            with torch.no_grad():
                output = self.model(input_tensor)
                
                # Handle different output formats
                if isinstance(output, dict):
                    output = output['out']
                
                # Get mask
                mask = torch.sigmoid(output[0, 0]).cpu().numpy()
            
            # Resize back to original size
            mask = cv2.resize(mask, (original_shape[1], original_shape[0]))
            
            return mask
        except Exception as e:
            print(f"❌ UNET prediction error: {e}")
            import traceback
            traceback.print_exc()
            raise


class SimpleUNet(nn.Module):
    """
    UNET implementation matching your trained model structure
    Based on inspection: conv1, conv2, conv3, conv4, bottleneck, upconv, conv_up, final
    """
    def __init__(self, in_channels=4, out_channels=1):
        super(SimpleUNet, self).__init__()
        
        # Encoder (Downsampling)
        self.conv1 = self.conv_block(in_channels, 64)  # 4 -> 64
        self.conv2 = self.conv_block(64, 128)           # 64 -> 128
        self.conv3 = self.conv_block(128, 256)          # 128 -> 256
        self.conv4 = self.conv_block(256, 512)          # 256 -> 512
        
        # Bottleneck
        self.bottleneck = self.conv_block(512, 1024)    # 512 -> 1024
        
        # Decoder (Upsampling)
        self.upconv4 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
        self.conv_up4 = self.conv_block(1024, 512)      # 1024 (concat) -> 512
        
        self.upconv3 = nn.ConvTranspose2d(512, 256, 2, stride=2)
        self.conv_up3 = self.conv_block(512, 256)       # 512 (concat) -> 256
        
        self.upconv2 = nn.ConvTranspose2d(256, 128, 2, stride=2)
        self.conv_up2 = self.conv_block(256, 128)       # 256 (concat) -> 128
        
        self.upconv1 = nn.ConvTranspose2d(128, 64, 2, stride=2)
        self.conv_up1 = self.conv_block(128, 64)        # 128 (concat) -> 64
        
        # Final output layer
        self.final = nn.Conv2d(64, out_channels, 1)
        
        self.pool = nn.MaxPool2d(2, 2)
    
    def conv_block(self, in_c, out_c):
        """Convolutional block with BatchNorm and ReLU"""
        return nn.Sequential(
            nn.Conv2d(in_c, out_c, 3, padding=1),
            nn.BatchNorm2d(out_c),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_c, out_c, 3, padding=1),
            nn.BatchNorm2d(out_c),
            nn.ReLU(inplace=True)
        )
    
    def forward(self, x):
        # Encoder with pooling
        enc1 = self.conv1(x)              # 64 channels
        enc2 = self.conv2(self.pool(enc1))  # 128 channels
        enc3 = self.conv3(self.pool(enc2))  # 256 channels
        enc4 = self.conv4(self.pool(enc3))  # 512 channels
        
        # Bottleneck
        bottleneck = self.bottleneck(self.pool(enc4))  # 1024 channels
        
        # Decoder with skip connections
        dec4 = self.upconv4(bottleneck)
        dec4 = torch.cat([dec4, enc4], dim=1)
        dec4 = self.conv_up4(dec4)
        
        dec3 = self.upconv3(dec4)
        dec3 = torch.cat([dec3, enc3], dim=1)
        dec3 = self.conv_up3(dec3)
        
        dec2 = self.upconv2(dec3)
        dec2 = torch.cat([dec2, enc2], dim=1)
        dec2 = self.conv_up2(dec2)
        
        dec1 = self.upconv1(dec2)
        dec1 = torch.cat([dec1, enc1], dim=1)
        dec1 = self.conv_up1(dec1)
        
        # Final output
        return self.final(dec1)


class YOLOModel:
    """Wrapper for YOLO detection model"""
    
    def __init__(self, model_path: str, device: str = "cpu"):
        self.device = device
        self.model_path = model_path
        self.model = None
        
        try:
            self.load_model()
        except Exception as e:
            print(f"Failed to load YOLO model: {e}")
    
    def load_model(self):
        """Load the YOLO model"""
        try:
            # Option 1: If using Ultralytics YOLOv8
            try:
                from ultralytics import YOLO
                self.model = YOLO(self.model_path)
                self.model_type = "ultralytics"
                print(f"✅ YOLO model (Ultralytics) loaded")
                
                # Print model class names
                if hasattr(self.model, 'names'):
                    print(f"   Model can detect: {self.model.names}")
                return
            except ImportError:
                pass
            
            # Option 2: If using custom YOLO implementation
            self.model = torch.load(self.model_path, map_location=self.device)
            if hasattr(self.model, 'eval'):
                self.model.eval()
            self.model_type = "custom"
            print(f"✅ YOLO model loaded on {self.device}")
            
        except FileNotFoundError:
            print(f"⚠️ Model file not found: {self.model_path}")
            raise
    
    def predict(self, image: np.ndarray, confidence_threshold: float = 0.5, image_size: int = 640) -> List[Dict]:
        """Run YOLO detection"""
        if self.model is None:
            raise Exception("Model not loaded")
        
        detections = []
        
        try:
            if self.model_type == "ultralytics":
                # Ultralytics YOLO prediction with custom image size and augmentation
                results = self.model(
                    image, 
                    conf=confidence_threshold, 
                    imgsz=image_size, 
                    augment=True,  # Enable test-time augmentation for better detection
                    verbose=True
                )
                
                print(f"   YOLO found {len(results)} result(s) with conf>{confidence_threshold:.2f}, imgsz={image_size}")
                
                for result in results:
                    boxes = result.boxes
                    # Get class names from model
                    names = result.names if hasattr(result, 'names') else self.model.names
                    
                    print(f"   Processing {len(boxes)} box(es)")
                    
                    for i, box in enumerate(boxes):
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        
                        # Get actual class name from model
                        class_name = names[cls] if cls in names else f"class_{cls}"
                        
                        print(f"   Detection {i+1}: {class_name} with confidence {conf:.2f}")
                        
                        detections.append({
                            "id": f"yolo_{i}",
                            "bbox": [int(x1), int(y1), int(x2-x1), int(y2-y1)],
                            "center": [int((x1+x2)/2), int((y1+y2)/2)],
                            "area": float((x2-x1) * (y2-y1)),
                            "confidence": conf,
                            "class": class_name,
                            "class_id": cls,
                            "method": "yolo"
                        })
                
                print(f"   Total YOLO detections: {len(detections)}")
            
            else:
                # Custom YOLO implementation
                # Add your custom YOLO prediction code here
                with torch.no_grad():
                    # Preprocess and run inference
                    # This is model-specific - adjust to your implementation
                    pass
        
        except Exception as e:
            print(f"YOLO prediction error: {e}")
            raise
        
        return detections


class EnsembleModel:
    """Combine UNET and YOLO predictions"""
    
    def __init__(self, unet_model: UNetModel, yolo_model: YOLOModel):
        self.unet = unet_model
        self.yolo = yolo_model
    
    def predict(self, image: np.ndarray, confidence_threshold: float = 0.5) -> List[Dict]:
        """Ensemble prediction from both models"""
        detections = []
        
        # UNET predictions
        if self.unet and self.unet.model:
            mask = self.unet.predict(image)
            unet_dets = self._mask_to_detections(mask, image.shape)
            detections.extend(unet_dets)
        
        # YOLO predictions
        if self.yolo and self.yolo.model:
            yolo_dets = self.yolo.predict(image, confidence_threshold)
            detections.extend(yolo_dets)
        
        # Merge overlapping detections
        detections = self._merge_detections(detections)
        
        return detections
    
    def _mask_to_detections(self, mask: np.ndarray, image_shape: tuple) -> List[Dict]:
        """Convert segmentation mask to bounding boxes"""
        binary_mask = (mask > 0.5).astype(np.uint8)
        contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for i, contour in enumerate(contours):
            if cv2.contourArea(contour) < 100:
                continue
            
            x, y, w, h = cv2.boundingRect(contour)
            detections.append({
                "id": f"unet_{i}",
                "bbox": [int(x), int(y), int(w), int(h)],
                "center": [int(x + w/2), int(y + h/2)],
                "area": float(cv2.contourArea(contour)),
                "confidence": 0.85,
                "class": "camouflage",
                "method": "unet"
            })
        
        return detections
    
    def _merge_detections(self, detections: List[Dict], iou_threshold: float = 0.5) -> List[Dict]:
        """Merge overlapping detections using weighted averaging"""
        # Simple NMS for now
        if len(detections) <= 1:
            return detections
        
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
        keep = []
        
        for det in detections:
            should_keep = True
            for kept_det in keep:
                if self._compute_iou(det['bbox'], kept_det['bbox']) > iou_threshold:
                    should_keep = False
                    break
            if should_keep:
                keep.append(det)
        
        return keep
    
    def _compute_iou(self, box1, box2):
        """Compute IoU between two boxes"""
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2
        
        x_left = max(x1, x2)
        y_top = max(y1, y2)
        x_right = min(x1 + w1, x2 + w2)
        y_bottom = min(y1 + h1, y2 + h2)
        
        if x_right < x_left or y_bottom < y_top:
            return 0.0
        
        intersection = (x_right - x_left) * (y_bottom - y_top)
        area1 = w1 * h1
        area2 = w2 * h2
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0

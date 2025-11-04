"""
Camouflage Detection Module
Detects camouflaged objects using computer vision techniques
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple

class CamouflageDetector:
    def __init__(self):
        """Initialize the camouflage detector"""
        self.detection_threshold = 0.5
        
    def detect(self, image_path: str) -> List[Dict]:
        """
        Detect camouflaged objects in an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            List of detection dictionaries with bounding boxes and confidence
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return []
        
        # Convert to different color spaces for analysis
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        detections = []
        
        # Method 1: Edge detection for camouflaged objects
        edges = cv2.Canny(gray, 50, 150)
        
        # Method 2: Texture analysis using Laplacian
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        laplacian_abs = np.abs(laplacian)
        
        # Method 3: Color variance detection
        color_variance = self._detect_by_color_variance(hsv)
        
        # Combine detection methods
        combined = self._combine_detections(edges, laplacian_abs, color_variance)
        
        # Find contours of detected regions
        contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            
            # Filter small detections
            if area < 100:
                continue
                
            x, y, w, h = cv2.boundingRect(contour)
            
            # Calculate confidence based on detection strength
            roi = combined[y:y+h, x:x+w]
            confidence = np.mean(roi) / 255.0
            
            if confidence > self.detection_threshold:
                detections.append({
                    'id': i,
                    'bbox': [x, y, w, h],
                    'confidence': float(confidence),
                    'area': float(area),
                    'center': [int(x + w/2), int(y + h/2)],
                    'type': 'camouflaged_object'
                })
        
        return detections
    
    def _detect_by_color_variance(self, hsv_image: np.ndarray) -> np.ndarray:
        """Detect regions with unusual color patterns"""
        # Calculate local color variance
        h, s, v = cv2.split(hsv_image)
        
        # Apply local standard deviation
        kernel_size = 15
        kernel = np.ones((kernel_size, kernel_size), np.float32) / (kernel_size * kernel_size)
        
        s_mean = cv2.filter2D(s.astype(np.float32), -1, kernel)
        s_sq_mean = cv2.filter2D((s.astype(np.float32) ** 2), -1, kernel)
        s_variance = s_sq_mean - (s_mean ** 2)
        
        # Normalize and threshold
        s_variance_norm = cv2.normalize(s_variance, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        _, variance_mask = cv2.threshold(s_variance_norm, 30, 255, cv2.THRESH_BINARY)
        
        return variance_mask
    
    def _combine_detections(self, edges: np.ndarray, laplacian: np.ndarray, 
                           color_variance: np.ndarray) -> np.ndarray:
        """Combine multiple detection methods"""
        # Normalize all inputs
        edges_norm = cv2.normalize(edges, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        laplacian_norm = cv2.normalize(laplacian, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        
        # Weighted combination
        combined = cv2.addWeighted(edges_norm, 0.3, laplacian_norm, 0.4, 0)
        combined = cv2.addWeighted(combined, 1.0, color_variance, 0.3, 0)
        
        # Apply morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
        combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel)
        
        # Threshold
        _, binary = cv2.threshold(combined, 100, 255, cv2.THRESH_BINARY)
        
        return binary
    
    def annotate_image(self, image_path: str, detections: List[Dict], 
                       output_path: str) -> None:
        """Draw detection bounding boxes on image"""
        image = cv2.imread(image_path)
        
        for detection in detections:
            x, y, w, h = detection['bbox']
            confidence = detection['confidence']
            
            # Draw bounding box
            color = (0, 255, 0)  # Green
            cv2.rectangle(image, (x, y), (x + w, y + h), color, 2)
            
            # Draw label
            label = f"Camo: {confidence:.2f}"
            cv2.putText(image, label, (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        cv2.imwrite(output_path, image)

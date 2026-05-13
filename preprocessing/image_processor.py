"""
Image Processing Utilities
"""

import cv2
import numpy as np
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

class ImageProcessor:
    """Image processing and preprocessing utilities"""
    
    def __init__(self):
        # Must match the trained model's expected input size.
        # The custom CNN in quick_train.py uses IMG_SIZE=128.
        self.target_size = (128, 128)
        # Simple 0-1 rescaling (the CNN was trained with rescale=1./255, NOT ImageNet norm)
        self.pixel_mean = np.array([0.0, 0.0, 0.0])
        self.pixel_std = np.array([255.0, 255.0, 255.0])
    
    def preprocess(self, image):
        """
        Preprocess image for model input
        Args:
            image: Input image as numpy array (H, W, 3)
        Returns:
            processed_image: Normalized image (224, 224, 3)
        """
        # 1. Resize
        image_resized = cv2.resize(image, self.target_size)
        
        # 2. Enhance contrast using CLAHE
        if len(image_resized.shape) == 3:
            lab = cv2.cvtColor(image_resized, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            
            image_enhanced = cv2.merge([l, a, b])
            image_enhanced = cv2.cvtColor(image_enhanced, cv2.COLOR_LAB2RGB)
        else:
            image_enhanced = image_resized
        
        # 3. Normalize: simple 0-1 rescaling to match training (rescale=1./255)
        image_normalized = image_enhanced.astype(np.float32) / 255.0

        return image_normalized
    
    def overlay_heatmap(self, original_image, heatmap, alpha=0.4):
        """
        Overlay Grad-CAM heatmap on original image
        """
        if heatmap.shape[:2] != original_image.shape[:2]:
            heatmap = cv2.resize(heatmap, (original_image.shape[1], original_image.shape[0]))
        
        if len(heatmap.shape) == 2:
            heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        else:
            heatmap_color = heatmap
        
        original_image = original_image.astype(np.float32)
        heatmap_color = heatmap_color.astype(np.float32)
        
        result = (1 - alpha) * original_image + alpha * heatmap_color
        result = np.clip(result, 0, 255).astype(np.uint8)
        return result
    
    def enhance_image(self, image):
        """Enhance image for better visualization"""
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], 1.2)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        enhanced = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
        enhanced = cv2.convertScaleAbs(enhanced, alpha=1.1, beta=10)
        return enhanced

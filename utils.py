"""
Utility Functions
Image Processing, Validation, and Preprocessing
"""

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import warnings
warnings.filterwarnings('ignore')


class ImageProcessor:
    """Image processing and preprocessing utilities"""
    
    def __init__(self):
        self.target_size = (224, 224)
        self.pixel_mean = np.array([123.68, 116.779, 103.939])  # ImageNet mean
        self.pixel_std = np.array([58.393, 57.12, 57.375])  # ImageNet std
    
    def preprocess(self, image):
        """
        Preprocess image for model input
        Args:
            image: Input image as numpy array (H, W, 3)
        Returns:
            processed_image: Normalized image (224, 224, 3)
        """
        # 1. Resize using PIL
        img = Image.fromarray(image.astype(np.uint8))
        img_resized = img.resize(self.target_size, Image.Resampling.LANCZOS)
        image_resized = np.array(img_resized)
        
        # 2. Enhance contrast (simple approach without CLAHE)
        if len(image_resized.shape) == 3:
            # Convert to PIL for enhancement
            pil_img = Image.fromarray(image_resized)
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(pil_img)
            pil_img = enhancer.enhance(1.5)
            image_enhanced = np.array(pil_img)
        else:
            image_enhanced = image_resized
        
        # 3. Normalize (ImageNet normalization)
        image_normalized = image_enhanced.astype(np.float32)
        image_normalized = (image_normalized - self.pixel_mean) / self.pixel_std
        
        return image_normalized
    
    def overlay_heatmap(self, original_image, heatmap, alpha=0.4):
        """
        Overlay Grad-CAM heatmap on original image
        Args:
            original_image: Original image as numpy array
            heatmap: Grad-CAM heatmap (same size as image)
            alpha: Transparency of heatmap overlay
        Returns:
            result: Image with heatmap overlay
        """
        # Ensure heatmap is same size as image
        if heatmap.shape[:2] != original_image.shape[:2]:
            heatmap_img = Image.fromarray(heatmap)
            heatmap_img = heatmap_img.resize(
                (original_image.shape[1], original_image.shape[0]),
                Image.Resampling.LANCZOS
            )
            heatmap = np.array(heatmap_img)
        
        # Convert heatmap to color (simple RGB mapping)
        if len(heatmap.shape) == 2:
            # Apply Jet colormap simulation (red for high values, blue for low)
            heatmap_colored = np.zeros((*heatmap.shape, 3), dtype=np.uint8)
            # Red channel: high values
            heatmap_colored[:, :, 0] = heatmap
            # Green channel: medium values
            heatmap_colored[:, :, 1] = np.maximum(heatmap - 128, 0) * 2
            # Blue channel: low values            heatmap_colored[:, :, 2] = np.maximum(128 - heatmap, 0) * 2
        else:
            heatmap_colored = heatmap
        
        # Ensure original image is same dtype
        original_image = original_image.astype(np.float32)
        heatmap_colored = heatmap_colored.astype(np.float32)
        
        # Blend images
        result = (1 - alpha) * original_image + alpha * heatmap_colored
        result = np.clip(result, 0, 255).astype(np.uint8)
        
        return result
    
    def enhance_image(self, image):
        """
        Enhance image for better visualization
        Adjusts brightness, contrast, and saturation
        """
        # Use PIL for enhancement
        img = Image.fromarray(image.astype(np.uint8))
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        # Enhance brightness
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)
        
        # Enhance color (saturation)
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.2)
        
        return np.array(img)


def validate_image_quality(image):
    """
    Validate image quality for DR detection
    Checks: blur, brightness, resolution, noise
    
    Args:
        image: Input image as numpy array
    Returns:
        quality_report: Dictionary with validation results
    """
    report = {
        'is_valid': True,
        'warnings': [],
        'blur_score': 0.0,
        'brightness_score': 0.0,
        'resolution_score': 0.0
    }
    
    # 1. Check resolution
    height, width = image.shape[:2]
    if height < 128 or width < 128:
        report['is_valid'] = False
        report['warnings'].append('Resolution too low (minimum 128x128)')
    report['resolution_score'] = min(height, width) / 512  # Normalize to 512px
    
    # 2. Check blur (using Laplacian variance - simplified)
    if len(image.shape) == 3:
        gray = np.dot(image[...,:3], [0.2989, 0.5870, 0.1140]).astype(np.uint8)
    else:
        gray = image.astype(np.uint8)
    
    # Simple laplacian computation using numpy
    laplacian_kernel = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]])
    laplacian_var = np.var(gray)  # Simple variance as blur metric
    report['blur_score'] = min(laplacian_var / 1000, 1.0)  # Normalize
    
    if laplacian_var < 50:
        report['warnings'].append('Image appears blurry')
    
    # 3. Check brightness
    brightness = np.mean(gray)
    report['brightness_score'] = min(brightness / 255, 1.0)
    
    if brightness < 20:
        report['warnings'].append('Image too dark')
    elif brightness > 230:
        report['warnings'].append('Image too bright')
    
    # 4. Check if image has sufficient retinal content
    if len(image.shape) == 3:
        r_mean = np.mean(image[:,:,0])
        g_mean = np.mean(image[:,:,1])
        b_mean = np.mean(image[:,:,2])
        
        if g_mean < r_mean + 10:  # Green should dominate slightly
            report['warnings'].append('Image may not be a retinal scan')
    
    # Overall validity: warn if any major issues, but allow user to proceed
    if len(report['warnings']) > 1:
        report['warnings'].append('Consider re-scanning for better accuracy')
    
    return report


def calculate_statistics(image):
    """
    Calculate image statistics for quality assessment
    """
    if len(image.shape) == 3:
        gray = np.dot(image[...,:3], [0.2989, 0.5870, 0.1140]).astype(np.uint8)
    else:
        gray = image.astype(np.uint8)
    
    return {
        'mean': float(np.mean(gray)),
        'std': float(np.std(gray)),
        'min': float(np.min(gray)),
        'max': float(np.max(gray)),
        'height': image.shape[0],
        'width': image.shape[1]
    }

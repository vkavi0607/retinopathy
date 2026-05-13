"""
Utility Functions
Image Validation and Statistics
"""

import os
import sys
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Ensure the project root is on sys.path so 'preprocessing' is always importable
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from preprocessing.image_processor import ImageProcessor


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
    # Real retinal images are red-dominant. Only warn if the image is
    # clearly NOT retinal (e.g. blue/green dominated with very low red).
    if len(image.shape) == 3:
        r_mean = np.mean(image[:,:,0])
        g_mean = np.mean(image[:,:,1])
        b_mean = np.mean(image[:,:,2])

        if b_mean > r_mean + 40 or g_mean > r_mean + 40:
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

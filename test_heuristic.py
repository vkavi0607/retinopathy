import numpy as np
from PIL import Image
import os

def _image_heuristic(image):
    red_ch   = image[:, :, 0]
    green_ch = image[:, :, 1]
    blue_ch  = image[:, :, 2]

    # Exudates (yellow/white spots)
    exudates = np.mean((red_ch > 0.8) & (green_ch > 0.8)) * 100.0
    
    # Hemorrhages (dark red/black spots)
    hemorrhages = np.mean((red_ch < 0.4) & (green_ch < 0.2)) * 100.0
    
    # Blood vessel density / abnormal growth
    contrast = np.std(green_ch) * 100.0

    print(f"  Exudates: {exudates:.3f}, Hemorrhages: {hemorrhages:.3f}, Contrast: {contrast:.3f}")
    
    disease_score = exudates * 2.0 + hemorrhages * 1.5 + contrast * 0.5

    if disease_score < 4.0:
        return disease_score, "No DR"
    elif disease_score < 7.0:
        return disease_score, "Mild"
    elif disease_score < 12.0:
        return disease_score, "Moderate"
    else:
        return disease_score, "Severe"

for f in sorted(os.listdir('sample_images')):
    img = Image.open(f'sample_images/{f}').convert('RGB')
    img_arr = np.array(img).astype(np.float32) / 255.0
    print(f"\n{f}:")
    score, stage = _image_heuristic(img_arr)
    print(f"Score={score:.3f} -> {stage}")

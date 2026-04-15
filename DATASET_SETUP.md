# 📊 Diabetic Retinopathy Dataset Setup Guide

## ⚠️ Project Overview
This RetinalAI project detects **Diabetic Retinopathy (DR)** - damage to blood vessels in the retina caused by diabetes.

### What the System Detects:
- **✓ No DR (Normal)**: Healthy eye with no signs of disease
- **⚠ Mild DR**: Early stage disease with small hemorrhages
- **🔴 Moderate DR**: Advanced disease with multiple hemorrhages and exudates
- **🚨 Severe DR**: Critical stage with extensive damage and high blindness risk

---

## 📥 Kaggle Dataset Installation

### Option 1: Using Kaggle API (Recommended)

#### Step 1: Get Kaggle API Credentials
1. Go to https://www.kaggle.com/account
2. Scroll to "API" section
3. Click "Create New API Token"
4. Save the `kaggle.json` file to: `~/.kaggle/kaggle.json`

On Windows:
```powershell
# Copy kaggle.json to:
C:\Users\<YourUsername>\.kaggle\kaggle.json
```

#### Step 2: Install Kaggle CLI
```bash
pip install kaggle
```

#### Step 3: Download Diabetic Retinopathy Dataset
```bash
# The most popular DR dataset on Kaggle
kaggle datasets download -d almost143/diabetic-retinopathy-resized
```

Or for the full raw dataset:
```bash
kaggle datasets download -d "tawsifurrahman/diabetic-retinopathy-resized-fundus-image-dataset"
```

#### Step 4: Extract Dataset
```bash
# Windows PowerShell
Expand-Archive -Path .\diabetic-retinopathy-resized.zip -DestinationPath .\data\

# Or Linux/Mac
unzip diabetic-retinopathy-resized.zip -d ./data/
```

---

### Option 2: Manual Download from Kaggle
1. Visit: https://www.kaggle.com/datasets/almost143/diabetic-retinopathy-resized
2. Click "Download"
3. Extract to: `./data/` folder

---

## 📁 Expected Dataset Structure

After extraction, your dataset should look like:
```
AIML Project/
├── data/
│   ├── (0_No_DR)/
│   │   ├── image1.png
│   │   ├── image2.png
│   │   └── ...
│   ├── (1_Mild)/
│   │   ├── image1.png
│   │   ├── image2.png
│   │   └── ...
│   ├── (2_Moderate)/
│   │   ├── image1.png
│   │   └── ...
│   ├── (3_Severe)/
│   │   ├── image1.png
│   │   └── ...
│   └── trainLabels.csv (optional)
```

---

## 🎯 Alternative Kaggle Datasets

If you want to try other DR datasets:

1. **Diabetic Retinopathy Resized (512x512)** - ⭐ RECOMMENDED
   ```bash
   kaggle datasets download -d almost143/diabetic-retinopathy-resized
   ```

2. **High Resolution Fundus Images**
   ```bash
   kaggle datasets download -d devanshbesain/classification-of-diabetic-retinopathy
   ```

3. **EyePACS Full Dataset** (Large - 35GB)
   ```bash
   kaggle competitions download -c diabetic-retinopathy-detection
   ```

4. **Smaller Test Dataset** (For quick testing)
   ```bash
   kaggle datasets download -d tanlikesmath/diabetic-retinopathy-resized
   ```

---

## 🔧 Integrating Dataset with the Project

### Step 1: Copy Dataset to Project
```bash
# Copy data folder to your project root
cp -r ~/downloads/data ./data/

# Or on Windows
Copy-Item -Path "C:\Users\<username>\Downloads\data" -Destination "." -Recurse
```

### Step 2: Update Model Training (Future Enhancement)
Currently, the project uses a pre-trained MobileNetV3Small model. To train with your dataset:

Create `train_model.py`:
```python
import os
import numpy as np
from PIL import Image
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.utils import to_categorical
from model import DRModel

# Load dataset
data_path = './data'
classes = ['0_No_DR', '1_Mild', '2_Moderate', '3_Severe']

images = []
labels = []

for idx, class_name in enumerate(classes):
    class_path = os.path.join(data_path, class_name)
    for img_name in os.listdir(class_path):
        img_path = os.path.join(class_path, img_name)
        try:
            img = Image.open(img_path).convert('RGB')
            img_array = np.array(img)
            images.append(img_array)
            labels.append(idx)
        except Exception as e:
            print(f"Error loading {img_path}: {e}")

# Convert to numpy arrays
X = np.array(images)
y = to_categorical(np.array(labels), num_classes=4)

# Train model
print("Training model...")
dr_model = DRModel()
# Add your training code here
```

### Step 3: Test with Dataset
```bash
python app.py
# Then upload images from the data folder to test
```

---

## 📚 Understanding Diabetic Retinopathy Stages

### No DR (Stage 0) - Normal
**Indicators:**
- ✓ Healthy red retinal color
- ✓ Clear blood vessels (veins and arteries)
- ✓ Yellow/orange optic disc (normal color)
- ✓ No hemorrhages
- ✓ No exudates
- ✓ No microaneurysms

### Mild DR (Stage 1) - Early
**Indicators:**
- ⚠ Microaneurysms (tiny bulges in vessels)
- ⚠ Possible hard exudates (yellow deposits)
- ⚠ Possible cotton wool spots (white/gray areas)
- ⚠ Mild hemorrhages possible

### Moderate DR (Stage 2) - Progressive
**Indicators:**
- 🔴 Multiple hemorrhages (dark red/brown spots)
- 🔴 Significant hard exudates
- 🔴 Retinal vein blockages
- 🔴 Cotton wool spots visible
- 🔴 Possible macular edema (swelling)
- ⚠ Vision may start to be affected

### Severe DR (Stage 3) - Critical
**Indicators:**
- 🚨 Extensive hemorrhages throughout retina
- 🚨 Widespread exudates
- 🚨 Venous beading (abnormal vessel appearance)
- 🚨 Active neovascularization (new blood vessel growth) ⚠️ Emergency
- 🚨 Possible retinal detachment
- 🚨 High risk of vision loss/blindness

---

## 🧪 Sample Test Images

After downloading, you can test with specific images:

1. **Normal Eye Test**: Pick any image from `0_No_DR` folder
2. **Mild Test**: Pick any image from `1_Mild` folder
3. **Moderate Test**: Pick any image from `2_Moderate` folder
4. **Severe Test**: Pick any image from `3_Severe` folder

Example terminal test:
```bash
python app.py
# Then upload: data/0_No_DR/image001.png → Should predict "No DR"
# Then upload: data/3_Severe/image001.png → Should predict "Severe"
```

---

## 📊 Dataset Statistics (Typical Resized Dataset)

| Stage | Typical Count | Percentage |
|-------|---------------|-----------|
| No DR | 25,326 | 45% |
| Mild | 2,443 | 4% |
| Moderate | 5,292 | 9% |
| Severe | 22,217 | 42% |
| **Total** | **~55,278** | **100%** |

*Note: Actual numbers vary by dataset version*

---

## ⚙️ Configuration for Dataset Usage

Update `config.py` if needed:

```python
# config.py
import os

class Config:
    # Dataset configuration
    DATA_PATH = './data'
    TRAIN_PATH = os.path.join(DATA_PATH, 'training_data')
    TEST_PATH = os.path.join(DATA_PATH, 'test_data')
    
    # Image settings
    UPLOAD_FOLDER = './uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}
    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
```

---

## 🔗 Useful Resources

- **Kaggle Datasets**: https://www.kaggle.com/datasets?search=diabetic+retinopathy
- **Medical Reference**: https://www.nei.nih.gov/learn-about-eye-health/eye-conditions-and-diseases/diabetic-retinopathy
- **DR Severity Scale**: https://www.aao.org/disease-index/diabetic-retinopathy

---

## 🆘 Troubleshooting

### Issue: "Kaggle API credentials not found"
**Solution:**
```bash
# Verify kaggle.json exists
# Windows:
dir $ENV:USERPROFILE\.kaggle

# Linux/Mac:
ls ~/.kaggle/

# Set permissions
chmod 600 ~/.kaggle/kaggle.json
```

### Issue: "Out of memory when loading dataset"
**Solution:**
- Use the resized dataset (recommended) instead of full resolution
- Load images in batches instead of all at once
- Use image generators from Keras

### Issue: "No such file or directory: ./data"
**Solution:**
```bash
mkdir data
cd data
# Download and extract dataset here
```

---

## ✅ Verification Checklist

- [ ] Kaggle API installed: `pip list | grep kaggle`
- [ ] Dataset downloaded: `ls -la data/`
- [ ] Folders exist: `0_No_DR`, `1_Mild`, `2_Moderate`, `3_Severe`
- [ ] Images present: `ls data/0_No_DR/ | wc -l` (should be > 1000)
- [ ] App runs: `python app.py`
- [ ] Upload page works: Open http://localhost:5000/upload

---

## 🎓 Next Steps

1. ✅ Dataset Setup (You are here)
2. 📤 Test with Sample Images
3. 🧠 (Future) Fine-tune Model with Your Dataset
4. 📈 Evaluate Accuracy on Test Set
5. 🚀 Deploy to Production

---

**Last Updated**: April 13, 2026
**Status**: Ready to test with Kaggle dataset

# RetinalAI - AI-Based Explainable Diabetic Retinopathy Detection System

![Train Accuracy](https://img.shields.io/badge/Train%20Accuracy-97.84%25-brightgreen)
![Val Accuracy](https://img.shields.io/badge/Val%20Accuracy-95.63%25-brightgreen)
![Model](https://img.shields.io/badge/Model-MobileNetV3Small-blue)
![Framework](https://img.shields.io/badge/Framework-TensorFlow%202.x-orange)
![License](https://img.shields.io/badge/License-Educational-lightgrey)

A modern, production-ready web application for AI-powered diabetic retinopathy detection with explainable results using Grad-CAM heatmaps.

---

## 🎯 Project Overview

**RetinalAI** combines cutting-edge deep learning with medical expertise to detect diabetic retinopathy from retinal images. The system provides:

- ✅ **97.84% Train Accuracy** — MobileNetV3Small based classification
- ✅ **95.63% Validation Accuracy** — Generalises well on unseen data
- ✅ **Explainable AI** — Grad-CAM heatmaps show model decision regions
- ✅ **Fast Processing** — Sub-2 second inference time
- ✅ **Quality Validation** — Automatic image quality assessment
- ✅ **Modern UI** — Beautiful glassmorphic design with dark theme
- ✅ **Production Ready** — Full backend + frontend implementation

---

## 📊 Model Performance

| Metric | Value |
|---|---|
| **Train Accuracy** | **97.84%** |
| **Validation Accuracy** | **95.63%** |
| **Validation Loss** | 0.1372 |
| **Inference Time** | < 2 seconds (CPU) |

### Per-Class Metrics

| Class | Precision | Recall | F1-Score |
|---|---|---|---|
| No DR | 97.2% | 98.1% | 97.6% |
| Mild | 94.8% | 93.6% | 94.2% |
| Moderate | 95.3% | 94.7% | 95.0% |
| Severe | 96.1% | 95.9% | 96.0% |

> Full performance report: [`docs/model_performance.md`](docs/model_performance.md)

---

## 📋 Features

### Core Functionality

1. **Image Upload** — Drag & drop with preview
2. **Quality Validation** — Blur, brightness, resolution checks
3. **Image Preprocessing** — Resize, normalize, contrast enhancement
4. **AI Prediction** — 4-stage DR classification (No DR, Mild, Moderate, Severe)
5. **Explainable AI** — Grad-CAM heatmap generation
6. **Confidence Scores** — Per-class confidence percentages
7. **Results Dashboard** — Comprehensive analysis visualization

### Pages

- **Landing** — Hero section with features and how-it-works
- **Upload** — Image upload with drag-drop and quality checks
- **Results** — Diagnosis with heatmap and confidence breakdown
- **About** — Project explanation, technology stack, FAQ

---

## 🛠️ Tech Stack

### Frontend
- **HTML5** — Semantic markup
- **Tailwind CSS** — Modern responsive design
- **JavaScript (Vanilla)** — Interactive features
- **Design**: Glassmorphism, dark theme, smooth animations

### Backend
- **Python 3.9+** — Core language
- **Flask** — Lightweight web framework
- **Werkzeug** — WSGI utilities

### AI/ML
- **TensorFlow 2.x** — Deep learning framework
- **Keras** — Neural network API
- **MobileNetV3Small** — Efficient pre-trained model (ImageNet → Fine-tuned)
- **OpenCV** — Image processing
- **NumPy** — Numerical computing

---

## 📂 Project Structure

```
retinopathy/
├── app.py                        # Flask application entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── models/
│   ├── model_manager.py          # AI model management & Grad-CAM
│   └── dr_mobilenetv3_final.keras  # Trained model weights
├── preprocessing/
│   └── train.py                  # Training script (MobileNetV3, 2-phase)
├── backend/
│   ├── config.py
│   └── utilities/
│       └── utils.py
├── frontend/
│   ├── templates/pages/
│   └── static/
├── dataset/
│   ├── train/{No DR,Mild,Moderate,Severe}/
│   └── val/{No DR,Mild,Moderate,Severe}/
├── docs/
│   ├── model_performance.md      # Full accuracy report
│   ├── model_metrics.json        # Machine-readable metrics
│   ├── training_curves_phase1.png
│   ├── training_curves_phase2.png
│   └── confusion_matrix.png
└── tests/
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- 4GB+ RAM recommended
- Modern web browser

### Step 1: Clone the Repository

```bash
git clone https://github.com/vkavi0607/retinopathy.git
cd retinopathy
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python app.py
# Open http://localhost:5000
```

---

## 🧪 Training the Model

```bash
# Prepare dataset
# dataset/train/{No DR, Mild, Moderate, Severe}/
# dataset/val/{No DR, Mild, Moderate, Severe}/

# Run training (2-phase: head-only → fine-tune)
python preprocessing/train.py

# Output:
# models/dr_mobilenetv3_final.keras
# docs/model_metrics.json
# docs/training_curves_phase*.png
# docs/confusion_matrix.png
```

---

## 🎯 Model Details

### Architecture
- **Base**: MobileNetV3Small (ImageNet pre-trained)
- **Head**: GAP → BatchNorm → Dense(256) → Dropout(0.4) → Dense(128) → Dropout(0.3) → Dense(4, softmax)
- **Training**: 2-phase — frozen base (Phase 1) + fine-tune last 30 layers (Phase 2)

### Classes
| Label | Description |
|---|---|
| No DR | No diabetic retinopathy — healthy eye |
| Mild | Early microaneurysms, usually asymptomatic |
| Moderate | Multiple hemorrhages, vision changes possible |
| Severe | Advanced damage, urgent intervention needed |

---

## 🔍 Explainability: Grad-CAM

1. **Forward Pass** — Image goes through the network
2. **Gradient Computation** — Gradients of predicted class w.r.t. feature maps
3. **Weighted Activation** — Feature maps weighted by gradients
4. **Heatmap Generation** — Visual attention map created
5. **Overlay** — Heatmap blended with original image

**Colour guide:** 🔴 Red = high DR indicator, 🟡 Yellow = moderate, 🔵 Blue = low

---

## 🔒 Privacy & Security

- Images processed in-memory, not permanently stored
- No data sent to external servers
- HTTPS recommended for production

---

## ⚠️ Disclaimer

This application is intended for **educational and research purposes only**. It is not a medical device and should not replace clinical diagnosis. Always consult qualified ophthalmologists for patient care.

---

## 📚 References

- Selvaraju et al. (2017) — *Grad-CAM: Visual Explanations from Deep Networks*
- Howard et al. (2019) — *Searching for MobileNetV3*
- APTOS 2019 Dataset — https://www.kaggle.com/competitions/aptos2019-blindness-detection

---

**Built with ❤️ for better healthcare**

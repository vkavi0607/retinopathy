# RetinalAI - Complete Setup Guide

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Step-by-Step Installation](#step-by-step-installation)
3. [Running the Application](#running-the-application)
4. [Troubleshooting](#troubleshooting)
5. [First Use](#first-use)

---

## System Requirements

### Hardware
- **Minimum**: 2GB RAM, 2GHz CPU
- **Recommended**: 8GB RAM, Quad-core CPU, SSD storage
- **For GPU**: NVIDIA GPU with CUDA support (optional, for faster processing)

### Software
- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.9 or higher
- **Browser**: Chrome, Firefox, Safari, or Edge (modern versions)
- **Internet**: Required for first install (download dependencies)

### Free Disk Space
- **Minimum**: 2GB (for dependencies)
- **Recommended**: 5GB (for TensorFlow and models)

---

## Step-by-Step Installation

### ✅ Step 1: Download and Install Python

#### Windows
1. Go to https://www.python.org/downloads/
2. Click "Download Python 3.11" (or latest)
3. Run the installer
4. ⚠️ **Important**: Check "Add Python to PATH" during installation
5. Click "Install Now"
6. Wait for completion

#### macOS
```bash
# Using Homebrew (recommended)
brew install python3

# Or download from https://www.python.org/downloads/
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**Verify Installation:**
```bash
python --version
# Should show: Python 3.9.x or higher
```

---

### ✅ Step 2: Download Project Files

#### Option A: Download from GitHub (if available)
```bash
git clone https://github.com/yourusername/retinal-ai.git
cd retinal-ai
```

#### Option B: Manual Download
1. Download all project files as ZIP
2. Extract to a folder (e.g., `C:\retinal-ai` or `~/retinal-ai`)
3. Open terminal/command prompt
4. Navigate to folder: `cd retinal-ai`

---

### ✅ Step 3: Create Virtual Environment

**Purpose**: Isolated Python environment for this project (won't affect other projects)

#### Windows
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

#### macOS/Linux
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

✅ **Success**: When you see `(venv)` at the start of your terminal line, the virtual environment is active.

---

### ✅ Step 4: Install Dependencies

With virtual environment activated, run:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**What this does:**
- Downloads all required Python packages
- Installs Flask (web framework)
- Installs TensorFlow/Keras (AI/ML)
- Installs OpenCV (image processing)
- Takes 5-15 minutes depending on internet speed

**Expected Output:**
```
Successfully installed flask-3.0.0 tensorflow-2.14.0 opencv-python-4.8.0.76 ...
```

If you see errors:
- Check internet connection
- Ensure Python 3.9+ installed
- See [Troubleshooting](#troubleshooting) section

---

### ✅ Step 5: Prepare Project Folders

```bash
# Create necessary folders
mkdir templates
mkdir uploads
mkdir static
mkdir static/css
mkdir static/js
mkdir logs

# Verify project structure (Windows - use dir, Linux - use ls)
ls -la
```

**Expected structure:**
```
retinal-ai/
├── app.py
├── model.py
├── utils.py
├── config.py
├── requirements.txt
├── README.md
├── templates/          (folder)
├── uploads/            (folder)
├── static/             (folder)
└── venv/               (folder)
```

---

### ✅ Step 6: Create Environment File

```bash
# Copy example to .env
cp .env.example .env

# (Or manually create .env file with same contents)
```

Edit `.env` file (optional, defaults are fine):
```
FLASK_ENV=development
FLASK_DEBUG=True
```

---

## Running the Application

### Step 1: Start Virtual Environment

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 2: Start the Application

```bash
python app.py
```

**Expected Output:**
```
Loading DR Model...
Model loaded successfully!
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 3: Open in Browser

In your web browser, go to:
```
http://localhost:5000
```

You should see the RetinalAI landing page!

### Step 4: Navigate

- **Home**: View features and overview
- **Upload**: Upload retinal images for analysis
- **About**: Learn about technology and FAQ
- **Upload Page**: Drag-drop images for AI analysis

---

## First Use - Testing the Application

### 1. Get a Sample Image

You need a retinal fundus image (PNG, JPG, BMP, or TIFF format).

**Where to get sample images:**
- Google Images: Search "fundus photograph"
- Medical databases: Kaggle APTOS dataset
- Your eye care provider (with permission)

**Requirements:**
- Minimum 128×128 pixels
- Recommended: 512×512 or higher
- Good lighting (no glare)
- Clear view of optic disc

### 2. Upload an Image

1. Navigate to **Upload** page
2. Click or drag-drop your retinal image
3. Preview appears automatically
4. Click **"Analyze Image"** button
5. Wait 2-5 seconds for analysis

### 3. View Results

The system displays:
- **Diagnosis**: No DR / Mild / Moderate / Severe
- **Confidence Score**: 0-100%
- **Heatmap**: Shows where AI focused
- **Recommendations**: Next steps for patient
- **Confidence Breakdown**: Per-class scores

---

## Troubleshooting

### Issue 1: "Python not found"

**Cause**: Python not installed or not in PATH

**Solution**:
```bash
# Verify Python installed
python --version

# If fails:
# - Reinstall Python
# - Check "Add Python to PATH" during installation
# - Restart terminal
```

### Issue 2: "Virtual environment not activating"

**Windows:**
```bash
# Try alternative activation method
venv\Scripts\activate.bat

# Or use PowerShell
venv\Scripts\Activate.ps1
```

**If still failing:**
```bash
# Delete and recreate venv
rmdir /s venv
python -m venv venv
venv\Scripts\activate
```

### Issue 3: "pip: command not found"

**Solution**:
```bash
# Use python -m pip instead
python -m pip --version
python -m pip install -r requirements.txt
```

### Issue 4: "Port 5000 already in use"

**Cause**: Another application using port 5000

**Solution**:
```bash
# Change port in app.py
# Find: app.run(debug=True, host='0.0.0.0', port=5000)
# Change to: app.run(debug=True, host='0.0.0.0', port=5001)

# Or kill process using port
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -i :5000
kill -9 <PID>
```

### Issue 5: "ModuleNotFoundError" (missing packages)

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows

# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Issue 6: "TensorFlow installation fails"

**Common on older machines or limited resources**

**Solution**:
```bash
# Install CPU version (smaller, slower but works everywhere)
pip install tensorflow-cpu

# Or upgrade pip first
python -m pip install --upgrade pip
pip install tensorflow
```

### Issue 7: Image upload fails

**Cause**: File too large, wrong format, or permission error

**Solution**:
- Check file size (max 16MB)
- Verify format (PNG, JPG, BMP, TIFF)
- Check write permission on `uploads/` folder
- Clear browser cache

### Issue 8: Page shows "Cannot GET /results"

**Cause**: Results page accessed without upload

**Solution**:
- Go to **Upload** page
- Upload and analyze an image
- Results page will load properly

---

## Performance Tips

### Speed Up First Run
```bash
# First launch downloads TensorFlow (~500MB)
# Takes 5-15 minutes depending on internet
# Subsequent launches are instant
```

### Improve Performance
```bash
# For faster predictions, use GPU
# Install CUDA toolkit and cuDNN (optional)
# Requires NVIDIA GPU

# For now, CPU is sufficient for testing
```

### Monitor Resource Usage
- Open Activity Monitor (macOS)
- Open Task Manager (Windows)
- Monitor RAM usage during predictions
- Should use less than 2GB RAM

---

## Next Steps

### For Medical/Clinical Use
1. ✅ Test with sample images
2. ✅ Validate accuracy on your dataset
3. ✅ Review with ophthalmologist
4. ✅ Implement HIPAA compliance
5. ✅ Deploy to secure server

### For Development/Research
1. ✅ Modify model.py for custom models
2. ✅ Train on your own dataset
3. ✅ Experiment with different architectures
4. ✅ Add new features

### For Deployment
1. ✅ Choose hosting platform (Heroku, AWS, etc.)
2. ✅ Set DEBUG=False in production
3. ✅ Use proper SSL/HTTPS
4. ✅ Implement authentication
5. ✅ Set up monitoring and logging

---

## Quick Command Reference

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py

# Stop application
Ctrl + C

# Deactivate virtual environment
deactivate
```

---

## Getting Help

### Common Issues
1. Check **Troubleshooting** section above
2. Review **README.md** for more details
3. Check FAQ on **About** page

### Community
- Stack Overflow: Search "Flask" or "TensorFlow"
- GitHub Issues: If using version control
- Official Docs:
  - Flask: https://flask.palletsprojects.com/
  - TensorFlow: https://www.tensorflow.org/

### Professional Support
- For deployment assistance
- For model training and optimization
- For healthcare integration

---

## System Maintenance

### Regular Tasks
```bash
# Update dependencies (monthly)
pip install --upgrade pip
pip install -r requirements.txt --upgrade

# Clear cache
rm -rf __pycache__  # macOS/Linux
rmdir /s __pycache__  # Windows

# Clear uploads (if keeping test images)
rm -rf uploads/*  # macOS/Linux
del uploads\*  # Windows
```

### Backup
```bash
# Create backup before major changes
cp -r retinal-ai retinal-ai-backup  # macOS/Linux
xcopy retinal-ai retinal-ai-backup /E  # Windows
```

---

## ✅ Success Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (pip install -r requirements.txt)
- [ ] Project folders created (templates, uploads, static)
- [ ] Application starts (python app.py)
- [ ] Browser shows landing page (http://localhost:5000)
- [ ] Upload page accessible
- [ ] Sample image can be uploaded
- [ ] Analysis produces results with heatmap

**If all checkboxes are marked, your RetinalAI is ready to use! 🎉**

---

**Last Updated**: 2024
**Version**: 1.0.0
**Status**: Production Ready

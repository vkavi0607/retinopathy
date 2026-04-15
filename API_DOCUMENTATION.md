# RetinalAI API Documentation

## Overview

RetinalAI provides a RESTful API for diabetic retinopathy detection via HTTP requests. This document describes the API endpoints, request formats, and response structures.

---

## Base URL

```
http://localhost:5000/api
```

For production deployment, replace `localhost:5000` with your server address.

---

## Authentication

Currently, the API is public (development mode). For production use, implement authentication:

```python
# In app.py, add authentication decorator
from flask import request

def require_api_key(f):
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != os.environ.get('API_KEY'):
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/upload', methods=['POST'])
@require_api_key
def api_upload():
    # ... existing code
```

---

## Endpoints

### 1. Image Upload & Analysis

**Endpoint**: `POST /api/upload`

**Purpose**: Upload a retinal image and get AI-based diabetic retinopathy analysis.

#### Request

**Headers**:
```
Content-Type: multipart/form-data
```

**Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| file | File | Yes | Retinal image file (PNG, JPG, BMP, TIFF) |

**Example with cURL**:
```bash
curl -X POST \
  -F "file=@retinal_image.jpg" \
  http://localhost:5000/api/upload
```

**Example with Python**:
```python
import requests

url = "http://localhost:5000/api/upload"
files = {'file': open('retinal_image.jpg', 'rb')}
response = requests.post(url, files=files)
result = response.json()
print(result)
```

**Example with JavaScript**:
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:5000/api/upload', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error('Error:', error));
```

#### Response

**Success (200 OK)**:
```json
{
  "success": true,
  "diagnosis": "Mild",
  "confidence": 94.3,
  "confidence_scores": {
    "No DR": 2.1,
    "Mild": 94.3,
    "Moderate": 3.2,
    "Severe": 0.4
  },
  "heatmap": "data:image/png;base64,iVBORw0KGgoAAAANS...",
  "explanation": {
    "title": "Mild Diabetic Retinopathy",
    "description": "Early signs of diabetic retinopathy detected...",
    "severity": 1,
    "recommendation": "Schedule eye checkup within 3-6 months"
  },
  "quality_report": {
    "is_valid": true,
    "warnings": [],
    "blur_score": 0.92,
    "brightness_score": 0.85,
    "resolution_score": 0.95
  }
}
```

**Error (400 Bad Request)** - Invalid file:
```json
{
  "error": "Invalid file type. Only images allowed"
}
```

**Error (400 Bad Request)** - Image quality too low:
```json
{
  "error": "Image quality is too low",
  "details": {
    "is_valid": false,
    "warnings": [
      "Image appears blurry",
      "Image too dark"
    ],
    "blur_score": 0.2,
    "brightness_score": 0.1,
    "resolution_score": 0.8
  }
}
```

**Error (400 Bad Request)** - No file provided:
```json
{
  "error": "No file provided"
}
```

**Error (500 Internal Server Error)**:
```json
{
  "error": "Processing failed: [error message]"
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| success | boolean | Whether request was successful |
| diagnosis | string | DR stage: "No DR", "Mild", "Moderate", or "Severe" |
| confidence | float | Confidence percentage (0-100) |
| confidence_scores | object | Per-class confidence scores |
| heatmap | string | Base64 encoded heatmap image (data URI) |
| explanation | object | Patient-friendly explanation |
| quality_report | object | Image quality assessment |

#### Diagnosis Classes

| Class | Severity | Description |
|-------|----------|-------------|
| No DR | 0 | No diabetic retinopathy detected |
| Mild | 1 | Early signs, usually asymptomatic |
| Moderate | 2 | More significant retinal damage |
| Severe | 3 | Advanced damage, urgent intervention needed |

---

## Error Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Analysis completed successfully |
| 400 | Bad Request | Invalid file or missing parameters |
| 413 | Payload Too Large | File exceeds 16MB limit |
| 500 | Internal Error | Server processing error |
| 501 | Not Implemented | Endpoint not available |

---

## Rate Limiting (Future)

For production deployment, implement rate limiting:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/upload', methods=['POST'])
@limiter.limit("10 per minute")
def api_upload():
    # ... implementation
```

---

## Webhook Support (Future)

For asynchronous processing, implement webhooks:

```python
@app.route('/api/upload-async', methods=['POST'])
def api_upload_async():
    """
    Async upload with webhook callback
    
    Request Body:
    {
        "file": <binary>,
        "callback_url": "https://yourserver.com/webhook"
    }
    
    Will POST results to callback_url when ready
    """
    pass
```

---

## Batch Processing (Future)

For processing multiple images:

```python
@app.route('/api/batch', methods=['POST'])
def api_batch():
    """
    Process multiple images in batch
    
    Request Body:
    {
        "images": [<file1>, <file2>, ...]
    }
    
    Returns:
    {
        "results": [
            {prediction1},
            {prediction2},
            ...
        ]
    }
    """
    pass
```

---

## Usage Examples

### Example 1: Simple Python Script

```python
#!/usr/bin/env python3
"""
Simple script to analyze a retinal image
"""

import requests
import json
from pathlib import Path

def analyze_retinal_image(image_path):
    """Analyze a single retinal image"""
    
    # Check file exists
    if not Path(image_path).exists():
        print(f"Error: File not found: {image_path}")
        return
    
    # Prepare request
    url = "http://localhost:5000/api/upload"
    files = {'file': open(image_path, 'rb')}
    
    # Send request
    print(f"Analyzing {image_path}...")
    response = requests.post(url, files=files)
    
    # Handle response
    if response.status_code == 200:
        result = response.json()
        
        print("\n" + "="*50)
        print("ANALYSIS RESULTS")
        print("="*50)
        print(f"Diagnosis: {result['diagnosis']}")
        print(f"Confidence: {result['confidence']:.1f}%")
        print(f"\nConfidence Breakdown:")
        for stage, score in result['confidence_scores'].items():
            print(f"  {stage}: {score:.1f}%")
        
        print(f"\nRecommendation: {result['explanation']['recommendation']}")
        print("="*50 + "\n")
        
        return result
    else:
        error = response.json()
        print(f"Error: {error['error']}")
        return None

if __name__ == "__main__":
    # Example usage
    result = analyze_retinal_image("./sample_retinal_image.jpg")
```

### Example 2: Flask Web Hook

```python
"""
Integrate RetinalAI into your own Flask application
"""

from flask import Flask, request, jsonify
import requests

app = Flask(__name__)
RETINAL_AI_URL = "http://localhost:5000/api/upload"

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """
    Wrapper endpoint that calls RetinalAI
    """
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    # Forward to RetinalAI
    files = {'file': (file.filename, file.stream, file.content_type)}
    response = requests.post(RETINAL_AI_URL, files=files)
    
    return jsonify(response.json()), response.status_code

if __name__ == "__main__":
    app.run(debug=True, port=3000)
```

### Example 3: React Component

```javascript
/**
 * React component for RetinalAI integration
 */

import React, { useState } from 'react';

function RetinalAIAnalyzer() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleAnalyze = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(
        'http://localhost:5000/api/upload',
        { method: 'POST', body: formData }
      );

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analyzer">
      <input type="file" onChange={handleFileChange} />
      <button onClick={handleAnalyze} disabled={loading}>
        {loading ? 'Analyzing...' : 'Analyze'}
      </button>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="results">
          <h2>Diagnosis: {result.diagnosis}</h2>
          <p>Confidence: {result.confidence.toFixed(1)}%</p>
          <img src={result.heatmap} alt="Heatmap" />
          <p>{result.explanation.recommendation}</p>
        </div>
      )}
    </div>
  );
}

export default RetinalAIAnalyzer;
```

---

## CORS Configuration

By default, CORS is enabled for all origins. For production, restrict:

```python
from flask_cors import CORS

CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["POST"],
        "allow_headers": ["Content-Type"]
    }
})
```

---

## Performance Metrics

### Typical Response Times

| Operation | Time |
|-----------|------|
| Image upload | 0.5s |
| Image validation | 0.2s |
| AI prediction | 1-2s |
| Heatmap generation | 0.5s |
| **Total** | **2-3s** |

### File Size Limits

| Metric | Limit |
|--------|-------|
| Max file size | 16 MB |
| Recommended size | 512×512 px |
| Min resolution | 128×128 px |

---

## Best Practices

### 1. Error Handling
```python
try:
    response = requests.post(url, files=files, timeout=30)
    response.raise_for_status()
    result = response.json()
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

### 2. Input Validation
```python
# Validate before sending
ALLOWED_TYPES = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}
FILE_MAX_SIZE = 16 * 1024 * 1024  # 16MB

if file.size > FILE_MAX_SIZE:
    raise ValueError("File too large")

if file.extension.lower() not in ALLOWED_TYPES:
    raise ValueError("Invalid file type")
```

### 3. Response Handling
```python
result = response.json()

if result['success']:
    diagnosis = result['diagnosis']
    confidence = result['confidence']
    
    # Use results
    if confidence < 50:
        # Low confidence - recommend manual review
        notify_doctor()
else:
    error = result['error']
    # Handle error
```

---

## Versioning

Current API version: **v1.0**

Future versions may include:
- v2.0 - Multi-image batch processing
- v2.0 - Additional eye diseases
- v2.0 - Automated follow-up recommendations

---

## Support & Issues

For API issues:
1. Check this documentation
2. Review error messages carefully
3. Check file format and size
4. Verify server is running
5. Check logs: `tail logs/app.log`

---

**API Documentation v1.0**  
**Last Updated**: 2024  
**Status**: Production Ready

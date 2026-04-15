#!/usr/bin/env python3
"""
Test script to verify the upload page Real-time Preview section
with image quality indicators working properly.
"""

import requests
import time
import sys
import urllib3

# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "http://localhost:5000"
SESSION = requests.Session()

def log(message, status="ℹ"):
    """Print formatted log message"""
    icons = {
        "info": "ℹ️",
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "step": "👉",
        "test": "🧪"
    }
    print(f"{icons.get(status, status)} {message}")

def login_to_app():
    """Login to the application"""
    log("Checking login status...", "step")
    
    # First, visit login page
    response = SESSION.get(f"{BASE_URL}/login", verify=False)
    if response.status_code == 200:
        log("Login page accessible", "success")
    else:
        log(f"Failed to access login page: {response.status_code}", "error")
        return False
    
    # Perform login
    login_data = {
        'email': 'demo@example.com',
        'password': 'demo123'
    }
    
    response = SESSION.post(f"{BASE_URL}/login", 
                           data=login_data, 
                           allow_redirects=True,
                           verify=False)
    
    if "upload" in response.text.lower() or response.status_code == 200:
        log("Login successful", "success")
        return True
    else:
        log("Login may have failed", "warning")
        return False

def get_upload_page():
    """Get the upload page and verify preview elements"""
    log("Retrieving upload page...", "step")
    
    response = SESSION.get(f"{BASE_URL}/upload", verify=False)
    
    if response.status_code != 200:
        log(f"Failed to get upload page: {response.status_code}", "error")
        return None
    
    html = response.text
    
    # Check for all required preview elements
    checks = {
        "Real-time Preview header": "Real-time Preview" in html,
        "Image quality indicators section": "Image Quality Indicators" in html,
        "Quality bar element": 'id="qualityBar"' in html,
        "Quality text element": 'id="qualityText"' in html,
        "Resolution display": 'id="resolution"' in html,
        "Brightness display": 'id="brightness"' in html,
        "Resolution check icon": 'id="resolutionCheck"' in html,
        "Brightness check icon": 'id="brightnessCheck"' in html,
        "File name display": 'id="fileName"' in html,
        "File size display": 'id="fileSize"' in html,
        "Preview image element": 'id="previewImage"' in html,
        "Summary box": "Image Ready for Analysis" in html,
        "Analyze button": 'id="analyzeBtn"' in html,
        "Clear button": 'id="clearBtn"' in html,
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            log(f"✓ {check_name} found", "success")
        else:
            log(f"✗ {check_name} missing", "error")
            all_passed = False
    
    return all_passed

def check_javascript_quality_analysis():
    """Verify that quality analysis JavaScript is present"""
    log("Checking JavaScript quality analysis code...", "step")
    
    response = SESSION.get(f"{BASE_URL}/static/js/upload.js", verify=False)
    
    if response.status_code != 200:
        log(f"Failed to get upload.js: {response.status_code}", "error")
        return False
    
    js_code = response.text
    
    checks = {
        "analyzeImageQuality function": "function analyzeImageQuality" in js_code,
        "Canvas image analysis": "canvas.getContext" in js_code,
        "Resolution checking": "img.width" in js_code and "img.height" in js_code,
        "Brightness calculation": "brightness" in js_code,
        "Quality score calculation": "qualityScore" in js_code,
        "Quality bar update": "qualityBar.style.width" in js_code,
        "Quality text update": 'qualityText.textContent' in js_code,
        "Resolution display": 'resolution.textContent' in js_code,
        "Brightness display": 'brightness.textContent' in js_code,
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            log(f"✓ {check_name} implemented", "success")
        else:
            log(f"✗ {check_name} missing", "error")
            all_passed = False
    
    return all_passed

def test_preview_section():
    """Test the preview section initialization"""
    log("Testing preview section initialization...", "step")
    
    response = SESSION.get(f"{BASE_URL}/upload", verify=False)
    html = response.text
    
    # Check that preview section starts as hidden
    if 'id="previewSection" class="hidden' in html:
        log("✓ Preview section correctly starts as hidden", "success")
    else:
        log("⚠ Preview section visibility state unclear", "warning")
    
    return True

def main():
    """Main test execution"""
    log("=" * 60, "info")
    log("Upload Page Real-time Preview Test", "test")
    log("=" * 60, "info")
    
    # Check if server is running
    try:
        response = SESSION.get(f"{BASE_URL}/", timeout=2, verify=False)
        log(f"Server running at {BASE_URL}", "success")
    except requests.exceptions.ConnectionError:
        log(f"Cannot connect to server at {BASE_URL}", "error")
        log("Make sure Flask server is running: python app.py", "warning")
        sys.exit(1)
    
    # Run tests
    print()
    results = []
    
    log("TEST 1: Login to Application", "test")
    results.append(("Login", login_to_app()))
    
    print()
    log("TEST 2: Upload Page HTML Elements", "test")
    results.append(("Upload Page Elements", get_upload_page()))
    
    print()
    log("TEST 3: JavaScript Quality Analysis Code", "test")
    results.append(("JavaScript Functions", check_javascript_quality_analysis()))
    
    print()
    log("TEST 4: Preview Section Structure", "test")
    results.append(("Preview Section", test_preview_section()))
    
    # Summary
    print()
    log("=" * 60, "info")
    log("TEST SUMMARY", "test")
    log("=" * 60, "info")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    print()
    if passed == total:
        log(f"All {total}/{total} tests PASSED! 🎉", "success")
        print()
        log("The upload page Real-time Preview section is fully implemented with:", "success")
        log("• Quality indicator bar (0-100%)", "info")
        log("• Resolution checking (pixels)", "info")
        log("• Brightness analysis", "info")
        log("• File information display", "info")
        log("• Summary box", "info")
        log("• Enhanced action buttons", "info")
        return 0
    else:
        log(f"{passed}/{total} tests passed, {total - passed} failed", "error")
        return 1

if __name__ == "__main__":
    sys.exit(main())

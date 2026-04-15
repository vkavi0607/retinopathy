"""
Test script to verify disease name displays properly after upload
Tests both UI flow and API responses
"""

import requests
import json
import os
from PIL import Image
import numpy as np

BASE_URL = 'http://localhost:5000'
SESSION = requests.Session()

def test_login():
    """Test user login"""
    print("🔐 Testing login...")
    response = SESSION.post(f'{BASE_URL}/login', data={
        'username': 'demo',
        'password': 'demo123'
    }, allow_redirects=True)
    
    if response.status_code == 200:
        print("✓ Login successful")
        return True
    else:
        print("✗ Login failed")
        return False

def test_image_upload(image_path, test_name):
    """Test image upload and analysis"""
    print(f"\n📸 Testing upload: {test_name}")
    
    if not os.path.exists(image_path):
        print(f"✗ Image not found: {image_path}")
        return False
    
    with open(image_path, 'rb') as f:
        files = {'file': f}
        data = {
            'patient_name': f'Test Patient {test_name}',
            'patient_id': f'ID-{test_name}',
            'patient_age': '45',
            'patient_gender': 'M'
        }
        
        response = SESSION.post(
            f'{BASE_URL}/api/upload',
            files=files,
            data=data
        )
    
    if response.status_code != 200:
        print(f"✗ Upload failed with status {response.status_code}")
        print(f"Response: {response.text}")
        return False
    
    print("✓ Upload successful")
    
    # Now check the results page
    results_response = SESSION.get(f'{BASE_URL}/results')
    
    if results_response.status_code != 200:
        print("✗ Results page not accessible")
        return False
    
    print("✓ Results page accessible")
    
    # Parse the results to check diagnosis
    results_html = results_response.text
    
    # Check if diagnosis is in the HTML
    from html.parser import HTMLParser
    
    class DiagnosisParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.diagnosis = None
            self.confidence = None
            self.stage = None
            self.in_diagnosis = False
            
        def handle_data(self, data):
            if 'Diagnostic' in data or 'No DR' in data or 'Mild' in data or 'Moderate' in data or 'Severe' in data:
                self.diagnosis = data.strip()
    
    parser = DiagnosisParser()
    parser.feed(results_html)
    
    # More reliable check - look for specific diagnosis text
    diagnoses = ['No DR', 'Mild', 'Moderate', 'Severe']
    found_diagnosis = None
    
    for diag in diagnoses:
        if diag in results_html:
            found_diagnosis = diag
            break
    
    if found_diagnosis:
        print(f"✓ Diagnosis found in results: {found_diagnosis}")
    else:
        print("✗ No diagnosis found in results")
        print(f"Results page length: {len(results_html)}")
        # Print a sample of the results
        if len(results_html) > 500:
            print(f"Sample: {results_html[0:500]}...")
        return False
    
    # Check for heatmap image
    if '/uploads/heatmap_' in results_html:
        print("✓ Heatmap URL found in results")
    else:
        print("✗ Heatmap URL not found in results")
        return False
    
    # Check for stage information
    if 'Stage' in results_html or 'stage' in results_html:
        print("✓ Stage information found in results")
    else:
        print("⚠ Stage information not clearly visible")
    
    print(f"✓ Test '{test_name}' passed!")
    return True

def main():
    print("=" * 60)
    print("RetinalAI Disease Display Test Suite")
    print("=" * 60)
    
    # Test login
    if not test_login():
        print("\n❌ Cannot proceed - login failed")
        return False
    
    # Test with available sample images
    test_images = [
        ('sample_HEALTHY_normal.jpg', 'Healthy Eye'),
        ('sample_MILD_dr.jpg', 'Mild DR'),
        ('sample_MODERATE_dr.jpg', 'Moderate DR'),
        ('sample_SEVERE_dr.jpg', 'Severe DR'),
    ]
    
    results = []
    
    for image_file, test_name in test_images:
        image_path = os.path.join('d:/Client project/AIML Project', image_file)
        if os.path.exists(image_path):
            result = test_image_upload(image_path, test_name)
            results.append((test_name, result))
        else:
            print(f"⚠ Skipping {image_file} - not found")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Disease display is working correctly.")
        return True
    else:
        print("\n❌ Some tests failed. Check the output above.")
        return False

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)

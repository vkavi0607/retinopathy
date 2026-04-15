#!/usr/bin/env python3
"""Test upload of sample eye image"""

import requests
import json

# Login first
session = requests.Session()
response = session.post('http://localhost:5000/login', data={'username': 'demo', 'password': 'demo123'})
print(f'✓ Login: {response.status_code}')

# Upload healthy sample image
print("\n📤 Uploading healthy sample eye image...")
with open('static/img/sample_HEALTHY_normal.jpg', 'rb') as f:
    files = {'file': f}
    data = {
        'patient_name': 'Test Patient Demo',
        'patient_id': 'P001',
        'patient_age': '45',
        'patient_gender': 'Male'
    }
    response = session.post('http://localhost:5000/api/upload', files=files, data=data)
    print(f'Upload response: {response.status_code}')
    if response.status_code != 200:
        print(f'Error: {response.text[:500]}')
    else:
        result = response.json()
        print(f'✓ Upload successful: {result}')

# Check results page
print("\n📊 Accessing results page...")
response = session.get('http://localhost:5000/results')
print(f'Results page: {response.status_code}')

print("\n✅ Analysis complete! Visit http://localhost:5000/results to see the output.")

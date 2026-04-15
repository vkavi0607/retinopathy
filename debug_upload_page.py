#!/usr/bin/env python3
import requests
import sys

BASE_URL = "http://localhost:5000"
SESSION = requests.Session()

# Login
login_data = {
    'email': 'demo@example.com',
    'password': 'demo123'
}

response = SESSION.post(f"{BASE_URL}/login", 
                       data=login_data, 
                       allow_redirects=True,
                       verify=False)

# Get upload page
response = SESSION.get(f"{BASE_URL}/upload", verify=False)

html = response.text

# Find the preview section
if 'id="previewSection"' in html:
    print("✓ Preview section found")
    # Find the line where previewSection starts and print 50 lines
    lines = html.split('\n')
    for i, line in enumerate(lines):
        if 'id="previewSection"' in line:
            print(f"\nLines around previewSection (starting at line {i}):")
            for j in range(max(0, i), min(len(lines), i+60)):
                print(f"{j}: {lines[j][:120]}")
            break
else:
    print("✗ Preview section not found")
    
    # Let's check what sections ARE there
    print("\nSearching for section markers...")
    if 'id="uploadDropZone"' in html:
        print("✓ Found uploadDropZone")
    if 'id="loadingSection"' in html:
        print("✓ Found loadingSection")
    if 'id="errorSection"' in html:
        print("✓ Found errorSection")
    if 'previewImage' in html:
        print("✓ Found previewImage reference")
    
    # Check if the section exists inside a different structure
    print("\n\nSearching for 'Real-time Preview' text...")
    if 'Real-time Preview' in html:
        print("✓ 'Real-time Preview' text found!")
        lines = html.split('\n')
        for i, line in enumerate(lines):
            if 'Real-time Preview' in line:
                print(f"\nFound at line {i}:")
                for j in range(max(0, i-5), min(len(lines), i+10)):
                    print(f"{j}: {lines[j][:120]}")
    else:
        print("✗ 'Real-time Preview' text not found")

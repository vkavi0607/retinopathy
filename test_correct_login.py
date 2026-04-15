#!/usr/bin/env python3
import requests
import sys

BASE_URL = "http://localhost:5000"
SESSION = requests.Session()

# Login with correct credentials (username, not email)
login_data = {
    'username': 'demo',  # Changed from 'email' to 'username'
    'password': 'demo123'
}

print("Step 1: Logging in with correct credentials...")
response = SESSION.post(
    f"{BASE_URL}/login", 
    data=login_data, 
    allow_redirects=False,
    verify=False
)

print(f"Login response status: {response.status_code}")
if response.status_code in [301, 302, 303, 307, 308]:
    print(f"✓ Redirected to: {response.headers.get('Location')}")
    print(f"  Session after login: {SESSION.cookies.get_dict()}")

# Step 2: Get upload page
print("\nStep 2: Getting upload page...")
response = SESSION.get(f"{BASE_URL}/upload", verify=False)
print(f"Upload page status: {response.status_code}")

# Check what page we got
if '<title>Upload' in response.text or 'id="uploadDropZone"' in response.text:
    print("✓ Got the Upload page!")
elif '<title>Login' in response.text:
    print("✗ Still on Login page")
else:
    print("? Got unknown page")

# Now check for our elements
print("\n\nChecking for Real-time Preview elements...")
elements_to_find = [
    ('Real-time Preview text', 'Real-time Preview'),
    ('Image Quality Indicators', 'Image Quality Indicators'),
    ('Quality bar element', 'id="qualityBar"'),
    ('Preview section', 'id="previewSection"'),
    ('Preview image', 'id="previewImage"'),
    ('Resolution display', 'id="resolution"'),
    ('Brightness display', 'id="brightness"'),
]

html = response.text
found_count = 0
for name, search_text in elements_to_find:
    if search_text in html:
        print(f"✓ Found: {name}")
        found_count += 1
    else:
        print(f"✗ Not found: {name}")

print(f"\n{found_count}/{len(elements_to_find)} elements found")

if found_count == len(elements_to_find):
    print("\n✅ All elements present!")
else:
    print("\nShowing first 1500 characters of response:")
    print(html[:1500])

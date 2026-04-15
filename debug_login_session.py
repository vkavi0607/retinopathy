#!/usr/bin/env python3
import requests
import sys

BASE_URL = "http://localhost:5000"
SESSION = requests.Session()

# Step 1: Get the login page to initialize session
print("Step 1: Getting login page...")
response = SESSION.get(f"{BASE_URL}/login", verify=False)
print(f"✓ Login page status: {response.status_code}")
print(f"  Cookies after login page: {SESSION.cookies.get_dict()}")

# Step 2: Login
print("\nStep 2: Logging in...")
login_data = {
    'email': 'demo@example.com',
    'password': 'demo123'
}

response = SESSION.post(
    f"{BASE_URL}/login", 
    data=login_data, 
    allow_redirects=False,  # Don't follow redirects yet
    verify=False
)

print(f"Login response status: {response.status_code}")
print(f"Login response headers: {dict(response.headers)}")
print(f"Cookies after login: {SESSION.cookies.get_dict()}")

if response.status_code in [301, 302, 303, 307, 308]:
    print(f"Redirect to: {response.headers.get('Location')}")

# Step 3: Get upload page
print("\nStep 3: Getting upload page...")
response = SESSION.get(f"{BASE_URL}/upload", verify=False)
print(f"Upload page status: {response.status_code}")
print(f"Response length: {len(response.text)}")

# Check what page we got
if '<title>Upload' in response.text or 'Upload Image' in response.text:
    print("✓ Got the Upload page!")
elif '<title>Login' in response.text:
    print("✗ Still on Login page - authentication failed")
    # Try with a different approach
    print("\n\nTrying different login approach...")
else:
    print("? Got unknown page")

# Show first 500 chars
print(f"\nFirst 500 chars:\n{response.text[:500]}")

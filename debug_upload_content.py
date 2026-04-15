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

print(f"Status Code: {response.status_code}")
print(f"Content Length: {len(response.text)}")
print(f"Content Type: {response.headers.get('Content-Type')}")

# Print first 2000 characters to see if there's content
print("\nFirst 2000 characters of response:")
print(response.text[:2000])

# Check for error indicators
if 'error' in response.text.lower():
    print("\n⚠ Found 'error' in response")
if 'exception' in response.text.lower():
    print("\n⚠ Found 'exception' in response")
if 'traceback' in response.text.lower():
    print("\n⚠ Found 'traceback' in response")

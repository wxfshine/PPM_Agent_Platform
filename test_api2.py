import requests

url = 'http://localhost:8000/api/v1/users/login'
data = {'email': 'wangxf@example.com', 'password': 'wrong_password'}

try:
    response = requests.post(url, json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

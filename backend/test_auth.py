import requests

print("Registering...")
r1 = requests.post("http://127.0.0.1:8000/api/auth/register", json={"name": "test1", "email": "test1@example.com", "password": "testpass"})
print(r1.status_code, r1.text)

print("Logging in...")
data = {"username": "test1@example.com", "password": "testpass"}
r2 = requests.post("http://127.0.0.1:8000/api/auth/login", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
print(r2.status_code, r2.text)

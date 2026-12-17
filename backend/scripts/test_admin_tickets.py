import requests

BASE_URL = "http://127.0.0.1:8000"

# Administrator login
login = requests.post(
    f"{BASE_URL}/api/v1/auth/login",
    json={
        "email": "admin@example.com",
        "password": input("Enter administrator password: "),
    },
)

print("\n1. ADMIN LOGIN:", login.status_code)

if login.status_code != 200:
    print(login.text)
    raise SystemExit("Admin login failed")

headers = {
    "Authorization": f"Bearer {login.json()['access_token']}"
}

# View all tickets
response = requests.get(
    f"{BASE_URL}/api/v1/tickets",
    headers=headers,
)

print("\n2. ADMIN VIEW ALL TICKETS:", response.status_code)
print(response.text)

# Update ticket
update = requests.patch(
    f"{BASE_URL}/api/v1/tickets/1",
    headers=headers,
    json={
        "status": "in_progress",
        "priority": "medium",
    },
)

print("\n3. ADMIN UPDATE TICKET:", update.status_code)
print(update.text)

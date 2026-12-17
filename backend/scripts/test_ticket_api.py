import requests

BASE_URL = "http://127.0.0.1:8000"

# 1. Employee login
login_response = requests.post(
    f"{BASE_URL}/api/v1/auth/login",
    json={
        "email": "employee2@example.com",
        "password": "EmployeeTest@2026",
    },
)

print("\n1. EMPLOYEE LOGIN")
print("Status:", login_response.status_code)

if login_response.status_code != 200:
    print(login_response.text)
    raise SystemExit("Login failed")

token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 2. Create ticket
ticket_response = requests.post(
    f"{BASE_URL}/api/v1/tickets",
    headers=headers,
    json={
        "title": "Unable to access company portal",
        "description": "I cannot log in to the company employee portal. It displays an authentication error.",
        "category": "Technical Support",
        "priority": "high",
    },
)

print("\n2. CREATE SUPPORT TICKET")
print("Status:", ticket_response.status_code)
print(ticket_response.text)

if ticket_response.status_code != 201:
    raise SystemExit("Ticket creation failed")

# 3. Retrieve employee tickets
tickets_response = requests.get(
    f"{BASE_URL}/api/v1/tickets/my-tickets",
    headers=headers,
)

print("\n3. VIEW MY TICKETS")
print("Status:", tickets_response.status_code)
print(tickets_response.text)

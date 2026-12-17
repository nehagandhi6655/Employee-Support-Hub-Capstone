import requests
from getpass import getpass

BASE_URL = "http://127.0.0.1:8000"

employee_password = getpass("Employee2 password: ")
admin_password = getpass("Administrator password: ")

def login(email, password):
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    response.raise_for_status()
    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }

employee_headers = login("employee2@example.com", employee_password)
admin_headers = login("admin@example.com", admin_password)

# Register a second employee for cross-user access testing.
test_email = "securitytest@example.com"
test_password = "SecurityTest@2026"

registration = requests.post(
    f"{BASE_URL}/api/v1/auth/register",
    json={
        "full_name": "Security Test Employee",
        "email": test_email,
        "password": test_password,
    },
)

if registration.status_code not in (201, 409):
    raise SystemExit(f"Test employee registration failed: {registration.text}")

other_employee_headers = login(test_email, test_password)

results = []

# Test 1: Employee can access their own ticket.
response = requests.get(
    f"{BASE_URL}/api/v1/tickets/1",
    headers=employee_headers,
)
results.append(("Employee accesses own ticket", response.status_code == 200, response.status_code))

# Test 2: Employee cannot access another employee's ticket.
response = requests.get(
    f"{BASE_URL}/api/v1/tickets/1",
    headers=other_employee_headers,
)
results.append(("Employee cannot access another employee's ticket", response.status_code == 403, response.status_code))

# Test 3: Employee cannot update a ticket.
response = requests.patch(
    f"{BASE_URL}/api/v1/tickets/1",
    headers=employee_headers,
    json={"status": "closed"},
)
results.append(("Employee cannot update ticket", response.status_code == 403, response.status_code))

# Test 4: Employee cannot view all tickets.
response = requests.get(
    f"{BASE_URL}/api/v1/tickets",
    headers=employee_headers,
)
results.append(("Employee cannot view all tickets", response.status_code == 403, response.status_code))

# Test 5: Administrator can view all tickets.
response = requests.get(
    f"{BASE_URL}/api/v1/tickets",
    headers=admin_headers,
)
results.append(("Administrator can view all tickets", response.status_code == 200, response.status_code))

print("\nTICKET SECURITY TEST RESULTS")
print("-" * 55)

for name, passed, status_code in results:
    print(f"{'PASS' if passed else 'FAIL'} | {name} | HTTP {status_code}")

print("-" * 55)
print(f"Passed: {sum(result[1] for result in results)}/{len(results)}")

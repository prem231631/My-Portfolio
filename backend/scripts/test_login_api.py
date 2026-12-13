import getpass

import httpx


email = input("Admin email: ").strip()
password = getpass.getpass("Admin password: ")

try:
    response = httpx.post(
        "http://127.0.0.1:8000/api/auth/login",
        json={
            "email": email,
            "password": password,
        },
        timeout=10,
    )

    print("\n--- API Login Test ---")
    print(f"HTTP status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print("Login successful.")
        print(f"Admin: {data['admin']['email']}")
        print(f"Token type: {data['token_type']}")
        print(f"Expires in: {data['expires_in']} seconds")
        print("Access token: [hidden]")
    else:
        print("Response:", response.json())

except httpx.ConnectError:
    print("Could not connect. Is the FastAPI server running?")


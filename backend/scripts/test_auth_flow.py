
import getpass

import httpx


BASE_URL = "http://127.0.0.1:8000"


def main():
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password: ")

    with httpx.Client(base_url=BASE_URL, timeout=10) as client:

        # 1. Login
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        print("\n--- 1. LOGIN ---")
        print(f"Status: {login_response.status_code}")

        if login_response.status_code != 200:
            print("Login failed:", login_response.json())
            return

        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("Login successful.")

        # 2. Get current admin
        me_response = client.get(
            "/api/auth/me",
            headers=headers,
        )

        print("\n--- 2. GET CURRENT ADMIN ---")
        print(f"Status: {me_response.status_code}")

        if me_response.status_code == 200:
            print("Authenticated admin:", me_response.json()["email"])
        else:
            print("Failed:", me_response.json())
            return

        # 3. Logout
        logout_response = client.post(
            "/api/auth/logout",
            headers=headers,
        )

        print("\n--- 3. LOGOUT ---")
        print(f"Status: {logout_response.status_code}")

        if logout_response.status_code == 200:
            print(logout_response.json()["message"])
        else:
            print("Logout failed:", logout_response.json())
            return

        # 4. Reuse the old token
        old_token_response = client.get(
            "/api/auth/me",
            headers=headers,
        )

        print("\n--- 4. OLD TOKEN AFTER LOGOUT ---")
        print(f"Status: {old_token_response.status_code}")

        if old_token_response.status_code == 401:
            print("SUCCESS: Old token has been invalidated.")
        else:
            print("FAILED: Old token is still accepted.")

        print("\n--- AUTHENTICATION TEST COMPLETE ---")


if __name__ == "__main__":
    main()

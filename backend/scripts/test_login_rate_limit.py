import httpx


BASE_URL = "http://127.0.0.1:8000"


def main():
    email = input("Admin email: ").strip()

    print("\nTesting login rate limit...")
    print("Six requests will be sent using an intentionally incorrect password.")

    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        for attempt in range(1, 7):
            response = client.post(
                "/api/auth/login",
                json={
                    "email": email,
                    "password": "IntentionallyWrongPassword123!",
                },
            )

            print(
                f"Attempt {attempt}: HTTP {response.status_code}"
            )

    print("\nExpected: attempts 1-5 return 401; attempt 6 returns 429.")


if __name__ == "__main__":
    main()

import getpass
import sys
from pathlib import Path

from sqlalchemy import select

# Ensure the backend directory is available for app imports.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def main() -> None:
    print("\nCreate Portfolio Admin")
    print("-" * 30)

    email = input("Admin email: ").strip().lower()
    full_name = input("Full name: ").strip()

    if not email or len(email) > 255 or "@" not in email:
        print("Error: Enter a valid email address.")
        return

    if not full_name or len(full_name) > 150:
        print("Error: Full name must be between 1 and 150 characters.")
        return

    password = getpass.getpass("Password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if len(password) < 12 or len(password) > 128:
        print("Error: Password must be between 12 and 128 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    db = SessionLocal()

    try:
        existing_admin = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_admin:
            print("Error: An account with this email already exists.")
            return

        admin = User(
            email=email,
            full_name=full_name,
            password_hash=hash_password(password),
            is_active=True,
            token_version=0,
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("\nAdmin account created successfully.")
        print(f"Admin ID: {admin.id}")
        print(f"Email: {admin.email}")
        print(f"Name: {admin.full_name}")

    except Exception:
        db.rollback()
        print("\nError: Could not create the admin account.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()

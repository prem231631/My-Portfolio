
import getpass
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select

from app.core.security import verify_password
from app.db.session import SessionLocal
from app.models.user import User


email = input("Admin email: ").strip().lower()
password = getpass.getpass("Admin password: ")

db = SessionLocal()

try:
    admin = db.scalar(
        select(User).where(User.email == email)
    )

    print("\n--- Diagnostic Results ---")
    print(f"Account found: {admin is not None}")

    if admin:
        print(f"Stored email matches: {admin.email == email}")
        print(f"Account active: {admin.is_active}")
        print(f"Password hash exists: {bool(admin.password_hash)}")
        print(
            "Password verification:",
            verify_password(password, admin.password_hash),
        )
        print(f"Token version: {admin.token_version}")

finally:
    db.close()

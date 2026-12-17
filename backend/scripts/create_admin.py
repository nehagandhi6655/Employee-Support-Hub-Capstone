import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from getpass import getpass

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.user import User
from app.services.auth_service import hash_password


def create_admin():
    print("Employee Support Hub - Admin Setup")

    full_name = input("Enter administrator name: ").strip()
    email = input("Enter administrator email: ").strip().lower()
    password = getpass("Enter administrator password: ")
    confirm_password = getpass("Confirm administrator password: ")

    if not full_name or not email:
        print("Name and email are required.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with SessionLocal() as db:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("An account with this email already exists.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("\nAdministrator account created successfully.")
        print("Name:", admin.full_name)
        print("Email:", admin.email)
        print("Role:", admin.role)


if __name__ == "__main__":
    create_admin()
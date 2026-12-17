import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from getpass import getpass
from sqlalchemy import select
from app.core.database import SessionLocal
from app.models.user import User
from app.services.auth_service import hash_password

email = input("Employee email: ").strip().lower()
password = getpass("Enter new password: ")
confirm = getpass("Confirm new password: ")

if len(password) < 12:
    raise SystemExit("Password must contain at least 12 characters.")

if password != confirm:
    raise SystemExit("Passwords do not match.")

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == email))

    if not user:
        raise SystemExit("Employee account not found.")

    if user.role != "employee":
        raise SystemExit("This account is not an employee account.")

    user.hashed_password = hash_password(password)
    db.commit()

print("Employee password updated successfully.")

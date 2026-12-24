
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User


def main():
    email = input("Enter account email: ").strip().lower()

    password = getpass.getpass("Enter new password: ")
    confirm_password = getpass.getpass("Confirm new password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must be at least 12 characters.")
        return

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            print("User not found.")
            return

        user.password_hash = hash_password(password)
        db.commit()

        print(f"Password successfully reset for {email}")

    finally:
        db.close()


if __name__ == "__main__":
    main()

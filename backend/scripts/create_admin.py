
import sys
from pathlib import Path

# Add backend directory to Python import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.core.config import settings


def main():

    db = SessionLocal()

    try:
        existing = db.query(User).filter(
            User.email == settings.ADMIN_EMAIL
        ).first()

        if existing:
            print("Admin account already exists.")
            return

        name = input("Admin name: ")
        password = getpass.getpass("Admin password: ")

        if len(password) < 12:
            print("Admin password must be at least 12 characters.")
            return

        admin = User(
            name=name,
            email=settings.ADMIN_EMAIL,
            password_hash=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    main()

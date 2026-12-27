"""Prepare the database on every boot. Free Render has no shell, so this does it.
Each step is safe to repeat."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


def create_admin():
    password = os.getenv("ADMIN_PASSWORD", "")
    if not password:
        return
    if len(password) < 12:
        print("ADMIN_PASSWORD must be at least 12 characters; admin not created.")
        return

    from app.core.config import settings
    from app.core.database import SessionLocal
    from app.core.security import hash_password
    from app.models.user import User

    with SessionLocal() as db:
        if db.query(User).filter(User.email == settings.ADMIN_EMAIL).first():
            return
        db.add(User(name="Admin", email=settings.ADMIN_EMAIL,
                    password_hash=hash_password(password), role="admin"))
        db.commit()
        print("Admin account created.")


if __name__ == "__main__":
    run("-m", "alembic", "upgrade", "head")
    run("scripts/import_cricsheet_match.py")
    run("scripts/create_demo_match.py")
    create_admin()

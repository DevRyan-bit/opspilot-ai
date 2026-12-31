import os
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.models import User


def seed_initial_data(db: Session) -> None:
    """Idempotent seed for local development/demo. Creates default admin if none exists."""
    admin_user = os.getenv("SEED_ADMIN_USERNAME", "admin")
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@opspilot.local")
    admin_pass = os.getenv("SEED_ADMIN_PASSWORD") or secrets.token_urlsafe(16)
    existing = db.execute(select(User).where((User.username == admin_user) | (User.email == admin_email))).scalar_one_or_none()
    if not existing:
        db.add(User(email=admin_email, username=admin_user, password_hash=get_password_hash(admin_pass), role="admin", is_active=True))
        db.commit()
        print(f"Created admin user '{admin_user}' with password: {admin_pass}")


if __name__ == "__main__":
    from app.db.session import SessionLocal
    db = SessionLocal()
    try:
        seed_initial_data(db)
        print("Seed completed.")
    finally:
        db.close()

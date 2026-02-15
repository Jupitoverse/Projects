"""
Ensure super admin user exists on startup so login always works.
Email: abhi@indianaispectrum.com (lowercase), Password: Abhi@2906
"""
import os
import logging
from sqlalchemy import func
from app.models.database import SessionLocal
from app.models.user import User, UserProfile, UserRole, SubscriptionPlan
from app.core.security import get_password_hash, generate_referral_code

logger = logging.getLogger(__name__)

SUPER_ADMIN_EMAIL = (os.getenv("SUPER_ADMIN_EMAIL", "abhi@indianaispectrum.com")).strip().lower()
SUPER_ADMIN_PASSWORD = os.getenv("SUPER_ADMIN_PASSWORD", "Abhi@2906")
SUPER_ADMIN_NAME = os.getenv("SUPER_ADMIN_NAME", "Abhishek Agrahari")


def ensure_super_admin() -> None:
    """Create or update super admin if missing. Safe to call on every startup."""
    db = SessionLocal()
    try:
        # Find by case-insensitive email so we find existing user even if stored with different case
        admin = db.query(User).filter(func.lower(User.email) == SUPER_ADMIN_EMAIL).first()
        if admin:
            admin.email = SUPER_ADMIN_EMAIL  # normalize to lowercase
            admin.password_hash = get_password_hash(SUPER_ADMIN_PASSWORD)
            admin.full_name = SUPER_ADMIN_NAME
            admin.role = UserRole.SUPER_ADMIN
            admin.is_active = True
            admin.is_verified = True
            admin.linkedin_url = admin.linkedin_url or "https://www.linkedin.com/in/abhishek-agrahari-jupitoverse/"
            admin.github_url = admin.github_url or "https://github.com/Jupitoverse"
            db.commit()
            logger.info("Super admin updated: %s", SUPER_ADMIN_EMAIL)
        else:
            admin = User(
                email=SUPER_ADMIN_EMAIL,
                password_hash=get_password_hash(SUPER_ADMIN_PASSWORD),
                full_name=SUPER_ADMIN_NAME,
                username="jupitoverse",
                role=UserRole.SUPER_ADMIN,
                subscription_plan=SubscriptionPlan.PRO,
                subscription_active=True,
                referral_code=generate_referral_code(),
                is_active=True,
                is_verified=True,
                linkedin_url="https://www.linkedin.com/in/abhishek-agrahari-jupitoverse/",
                github_url="https://github.com/Jupitoverse",
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            profile = UserProfile(user_id=admin.id)
            db.add(profile)
            db.commit()
            logger.info("Super admin created: %s", SUPER_ADMIN_EMAIL)
    except Exception as e:
        logger.warning("Could not ensure super admin: %s", e)
        db.rollback()
    finally:
        db.close()

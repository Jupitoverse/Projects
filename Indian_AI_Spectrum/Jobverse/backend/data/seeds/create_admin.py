"""
Create Super Admin User - Abhishek Agrahari (Jupitoverse)
Credentials: abhi@indianaispectrum.com / Abhi@2906
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.models.database import SessionLocal, init_db
from app.models.user import User, UserProfile, UserRole, SubscriptionPlan
from app.core.security import get_password_hash, generate_referral_code

# Super admin credentials (use env vars in production). Email stored lowercase for login.
SUPER_ADMIN_EMAIL = (os.getenv("SUPER_ADMIN_EMAIL", "abhi@indianaispectrum.com")).strip().lower()
SUPER_ADMIN_PASSWORD = os.getenv("SUPER_ADMIN_PASSWORD", "Abhi@2906")
SUPER_ADMIN_NAME = os.getenv("SUPER_ADMIN_NAME", "Abhishek Agrahari")


def create_admin():
    """Create or update super admin user"""
    init_db()
    db = SessionLocal()

    try:
        admin = db.query(User).filter(User.email == SUPER_ADMIN_EMAIL).first()
        if admin:
            admin.password_hash = get_password_hash(SUPER_ADMIN_PASSWORD)
            admin.full_name = SUPER_ADMIN_NAME
            admin.role = UserRole.SUPER_ADMIN
            admin.is_active = True
            admin.is_verified = True
            admin.linkedin_url = "https://www.linkedin.com/in/abhishek-agrahari-jupitoverse/"
            admin.github_url = "https://github.com/Jupitoverse"
            db.commit()
            print(f"[OK] Super admin updated: {SUPER_ADMIN_EMAIL}")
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
            print("[OK] Super admin user created!")
        print(f"Email: {SUPER_ADMIN_EMAIL}")
        print("Password: (set via SUPER_ADMIN_PASSWORD or default)")
        return True
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()

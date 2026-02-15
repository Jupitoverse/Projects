"""
Run this from the backend folder to fix super admin and verify login.
  cd backend
  python check_login.py
"""
import sys
import os

# Ensure we run from backend directory
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BACKEND_DIR)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

EMAIL = "abhi@indianaispectrum.com"
PASSWORD = "Abhi@2906"

def main():
    print("Jobverse login check")
    print("=" * 50)
    from app.models.database import init_db, SessionLocal
    from app.core.ensure_admin import ensure_super_admin
    from app.models.user import User
    from sqlalchemy import func
    from app.core.security import verify_password

    print("1. Initializing database...")
    init_db()
    print("2. Ensuring super admin exists...")
    ensure_super_admin()
    db = SessionLocal()
    try:
        user = db.query(User).filter(func.lower(User.email) == EMAIL).first()
        if not user:
            print("ERROR: Super admin user not found after ensure_super_admin.")
            return 1
        print("   User found: id=%s email=%s" % (user.id, user.email))
        if not user.password_hash:
            print("ERROR: User has no password. Run ensure_super_admin again.")
            return 1
        ok = verify_password(PASSWORD, user.password_hash)
        if not ok:
            print("ERROR: Password does not match. Resetting password...")
            from app.core.security import get_password_hash
            user.password_hash = get_password_hash(PASSWORD)
            user.email = EMAIL
            db.commit()
            print("   Password reset. Try again.")
        else:
            print("3. Login check: OK (password correct)")
        print("=" * 50)
        print("Use in browser: email=%s  password=%s" % (EMAIL, PASSWORD))
        return 0
    finally:
        db.close()

if __name__ == "__main__":
    sys.exit(main() or 0)

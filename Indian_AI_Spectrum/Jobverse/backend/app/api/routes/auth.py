"""
Authentication API Routes
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
import re
import urllib.parse

from app.models.database import get_db
from app.models.user import User, UserProfile, SubscriptionPlan, UserRole, VerificationOtp
from app.core.security import (
    get_password_hash, verify_password,
    create_access_token, create_refresh_token, decode_token,
    generate_referral_code, generate_verification_code
)
from app.core.dependencies import get_current_user
from app.core.config import get_settings

router = APIRouter()


# Pydantic Schemas
class UserSignUp(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    referral_code: Optional[str] = None
    
    @field_validator('password')
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def email_lower(cls, v: str) -> str:
        return v.strip().lower() if isinstance(v, str) else v


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


class VerifyEmail(BaseModel):
    email: EmailStr
    code: str


class CompanyVerification(BaseModel):
    company_email: str  # company domain email


class GoogleTokenRequest(BaseModel):
    id_token: str  # Google ID token from frontend (Sign in with Google)


class SendOtpRequest(BaseModel):
    email_or_phone: str  # Email or phone number
    purpose: str = "signup"  # "signup" or "login"


class VerifySignupOtpRequest(BaseModel):
    email: EmailStr
    otp: str  # 6-digit OTP


@router.get("/config")
async def auth_config():
    """Public config for frontend: which OAuth providers are enabled and URLs."""
    settings = get_settings()
    return {
        "google_enabled": bool(settings.GOOGLE_CLIENT_ID),
        "google_client_id": settings.GOOGLE_CLIENT_ID,  # Frontend needs this for Sign in with Google
        "linkedin_enabled": bool(settings.LINKEDIN_CLIENT_ID and settings.LINKEDIN_REDIRECT_URI),
        "linkedin_login_url": f"/api/v1/auth/linkedin" if (settings.LINKEDIN_CLIENT_ID and settings.LINKEDIN_REDIRECT_URI) else None,
    }


def _token_response_for_user(user: User) -> TokenResponse:
    """Build TokenResponse for a user (used by login and OAuth)."""
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    plan = getattr(user.subscription_plan, "value", "free") if user.subscription_plan else "free"
    role = getattr(user.role, "value", user.role) if user.role else "user"
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user={
            "id": user.id,
            "email": user.email or "",
            "full_name": user.full_name,
            "subscription_plan": plan,
            "role": role,
            "is_verified": bool(user.is_verified),
            "is_verified_employee": bool(user.is_verified_employee),
            "referral_code": user.referral_code,
            "avatar_url": user.avatar_url,
        },
    )


@router.post("/signup")
async def signup(user_data: UserSignUp, db: Session = Depends(get_db)):
    """Register a new user. Sends OTP for verification; use /verify-signup-otp to complete."""
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    referrer = None
    if user_data.referral_code:
        referrer = db.query(User).filter(User.referral_code == user_data.referral_code).first()
        if not referrer:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid referral code")
    user = User(
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        referral_code=generate_referral_code(),
        referred_by=referrer.id if referrer else None,
        subscription_plan=SubscriptionPlan.FREE,
        role=UserRole.USER,
        is_active=True,
        is_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    profile = UserProfile(user_id=user.id)
    db.add(profile)
    if referrer:
        referrer.total_referrals = (referrer.total_referrals or 0) + 1
    db.commit()
    # Generate and store OTP (expires in 10 min)
    otp_code = generate_verification_code(6)
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    otp_row = VerificationOtp(email_or_phone=user_data.email, otp_code=otp_code, purpose="signup", expires_at=expires_at)
    db.add(otp_row)
    db.commit()
    # TODO: Send OTP via email/SMS. For dev, return in response.
    return {
        "pending_verification": True,
        "email": user_data.email,
        "message": "OTP sent to your email. Enter it below to complete signup.",
        "otp_for_testing": otp_code,  # Remove in production
    }


@router.post("/verify-signup-otp", response_model=TokenResponse)
async def verify_signup_otp(data: VerifySignupOtpRequest, db: Session = Depends(get_db)):
    """Verify OTP and complete signup. Returns tokens."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.is_verified:
        return _token_response_for_user(user)
    otp_row = (
        db.query(VerificationOtp)
        .filter(
            VerificationOtp.email_or_phone == data.email,
            VerificationOtp.purpose == "signup",
            VerificationOtp.otp_code == data.otp.strip(),
            VerificationOtp.expires_at >= datetime.utcnow(),
        )
        .order_by(VerificationOtp.created_at.desc())
        .first()
    )
    if not otp_row:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired OTP")
    user.is_verified = True
    db.delete(otp_row)
    db.commit()
    db.refresh(user)
    return _token_response_for_user(user)


@router.post("/send-otp")
async def send_otp(data: SendOtpRequest, db: Session = Depends(get_db)):
    """Send OTP to email or phone (for signup resend or login)."""
    otp_code = generate_verification_code(6)
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    otp_row = VerificationOtp(
        email_or_phone=data.email_or_phone.strip(),
        otp_code=otp_code,
        purpose=data.purpose,
        expires_at=expires_at,
    )
    db.add(otp_row)
    db.commit()
    # TODO: Send via email/SMS
    return {
        "message": "OTP sent.",
        "otp_for_testing": otp_code,
    }


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login with email and password. Email is matched case-insensitively."""
    email = credentials.email.strip().lower()
    user = db.query(User).filter(func.lower(User.email) == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This account uses sign-in with Google/LinkedIn. Please use that option to log in."
        )
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    user.last_login = datetime.utcnow()
    db.commit()
    return _token_response_for_user(user)


@router.post("/refresh")
async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token"""
    payload = decode_token(request.refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    plan = getattr(current_user.subscription_plan, "value", "free") if current_user.subscription_plan else "free"
    role = getattr(current_user.role, "value", "user") if current_user.role else "user"
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "username": current_user.username,
        "avatar_url": current_user.avatar_url,
        "bio": current_user.bio,
        "subscription_plan": plan,
        "subscription_active": current_user.subscription_active,
        "role": role,
        "is_verified": current_user.is_verified,
        "is_verified_employee": current_user.is_verified_employee,
        "verified_company_email": current_user.verified_company_email,
        "current_company_name": current_user.current_company_name,
        "current_title": current_user.current_title,
        "linkedin_url": current_user.linkedin_url,
        "github_url": current_user.github_url,
        "referral_code": current_user.referral_code,
        "referral_earnings": current_user.referral_earnings,
        "total_referrals": current_user.total_referrals,
        "created_at": current_user.created_at.isoformat() if getattr(current_user, "created_at", None) else None,
    }


@router.post("/verify-company-email")
async def verify_company_email(
    data: CompanyVerification,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start company email verification process"""
    # Check if email is corporate (not gmail, yahoo, etc.)
    personal_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'icloud.com']
    domain = data.company_email.split('@')[-1].lower()
    
    if domain in personal_domains:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please use your company email address"
        )
    
    # Generate verification code
    code = generate_verification_code()
    
    # Store verification info
    current_user.verified_company_email = data.company_email
    current_user.verification_code = code
    current_user.verification_expires = datetime.utcnow() + timedelta(hours=24)
    db.commit()
    
    # In production, send email here
    # For now, return the code for testing
    return {
        "message": f"Verification code sent to {data.company_email}",
        "code_for_testing": code  # Remove in production
    }


@router.post("/confirm-company-verification")
async def confirm_company_verification(
    data: VerifyEmail,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Confirm company email verification"""
    if current_user.verified_company_email != data.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email mismatch"
        )
    
    if current_user.verification_code != data.code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code"
        )
    
    if current_user.verification_expires < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code expired"
        )
    
    # Mark as verified employee
    current_user.is_verified_employee = True
    current_user.verification_code = None
    db.commit()
    
    return {"message": "Company email verified successfully! You now have a verified badge."}


@router.post("/change-password")
async def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    if not verify_password(data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    current_user.password_hash = get_password_hash(data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}


@router.get("/referral-stats")
async def get_referral_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's referral statistics"""
    return {
        "referral_code": current_user.referral_code,
        "total_referrals": current_user.total_referrals or 0,
        "referral_earnings": current_user.referral_earnings or 0,
        "earnings_per_referral": 146,
        "referral_link": f"https://jobhunt.indianaispectrum.com/signup?ref={current_user.referral_code}"
    }


# ---------- OAuth: Google (ID token from frontend) ----------
@router.post("/google", response_model=TokenResponse)
async def login_google(payload: GoogleTokenRequest, db: Session = Depends(get_db)):
    """Login or signup with Google ID token (from Sign in with Google button)."""
    settings = get_settings()
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured. Set GOOGLE_CLIENT_ID in .env",
        )
    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests
        idinfo = id_token.verify_oauth2_token(
            payload.id_token, google_requests.Request(), settings.GOOGLE_CLIENT_ID
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google token",
        ) from e
    email = idinfo.get("email")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google account did not provide email",
        )
    oauth_id = idinfo.get("sub")
    full_name = idinfo.get("name") or email.split("@")[0]
    picture = idinfo.get("picture")
    user = db.query(User).filter(
        (User.oauth_provider == "google") & (User.oauth_id == oauth_id)
    ).first()
    if not user:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.oauth_provider = "google"
            user.oauth_id = oauth_id
            user.avatar_url = picture or user.avatar_url
            if not user.full_name:
                user.full_name = full_name
        else:
            user = User(
                email=email,
                password_hash=None,
                full_name=full_name,
                avatar_url=picture,
                oauth_provider="google",
                oauth_id=oauth_id,
                referral_code=generate_referral_code(),
                subscription_plan=SubscriptionPlan.FREE,
                role=UserRole.USER,
                is_active=True,
                is_verified=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            profile = UserProfile(user_id=user.id)
            db.add(profile)
            db.commit()
    else:
        user.last_login = datetime.utcnow()
        if picture and not user.avatar_url:
            user.avatar_url = picture
        db.commit()
        db.refresh(user)
    return _token_response_for_user(user)
# ---------- OAuth: LinkedIn (redirect flow) ----------
def _linkedin_auth_url(state: str) -> str:
    settings = get_settings()
    if not settings.LINKEDIN_CLIENT_ID or not settings.LINKEDIN_REDIRECT_URI:
        return ""
    base = "https://www.linkedin.com/oauth/v2/authorization"
    params = {
        "response_type": "code",
        "client_id": settings.LINKEDIN_CLIENT_ID,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
        "state": state,
        "scope": "openid profile email",
    }
    return f"{base}?{urllib.parse.urlencode(params)}"
@router.get("/linkedin")
async def login_linkedin_redirect(request: Request):
    """Redirect user to LinkedIn consent page."""
    import secrets
    settings = get_settings()
    if not settings.LINKEDIN_CLIENT_ID or not settings.LINKEDIN_REDIRECT_URI:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LinkedIn sign-in is not configured.",
        )
    state = secrets.token_urlsafe(32)
    request.session["oauth_state"] = state  # requires SessionMiddleware; fallback: pass state in redirect_uri
    url = _linkedin_auth_url(state)
    return RedirectResponse(url=url)
@router.get("/linkedin/callback")
async def login_linkedin_callback(
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Exchange LinkedIn code for token and create/update user; redirect to frontend with tokens."""
    import httpx
    settings = get_settings()
    frontend_url = settings.FRONTEND_URL.rstrip("/")
    if error:
        return RedirectResponse(url=f"{frontend_url}/login.html?error=linkedin_denied")
    if not code:
        return RedirectResponse(url=f"{frontend_url}/login.html?error=no_code")
    if not settings.LINKEDIN_CLIENT_ID or not settings.LINKEDIN_CLIENT_SECRET:
        return RedirectResponse(url=f"{frontend_url}/login.html?error=config")
    token_url = "https://www.linkedin.com/oauth/v2/accessToken"
    token_data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
        "client_id": settings.LINKEDIN_CLIENT_ID,
        "client_secret": settings.LINKEDIN_CLIENT_SECRET,
    }
    async with httpx.AsyncClient() as client:
        token_res = await client.post(
            token_url,
            data=token_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if token_res.status_code != 200:
            return RedirectResponse(url=f"{frontend_url}/login.html?error=token_failed")
        token_json = token_res.json()
        access_tok = token_json.get("access_token")
        if not access_tok:
            return RedirectResponse(url=f"{frontend_url}/login.html?error=token_failed")
        user_res = await client.get(
            "https://api.linkedin.com/v2/userinfo",
            headers={"Authorization": f"Bearer {access_tok}"},
        )
        if user_res.status_code != 200:
            return RedirectResponse(url=f"{frontend_url}/login.html?error=profile_failed")
        li_user = user_res.json()
    email = li_user.get("email")
    if not email:
        return RedirectResponse(url=f"{frontend_url}/login.html?error=no_email")
    oauth_id = li_user.get("sub")
    full_name = li_user.get("name") or email.split("@")[0]
    picture = li_user.get("picture")
    user = db.query(User).filter(
        (User.oauth_provider == "linkedin") & (User.oauth_id == oauth_id)
    ).first()
    if not user:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.oauth_provider = "linkedin"
            user.oauth_id = oauth_id
            user.avatar_url = picture or user.avatar_url
            if not user.full_name:
                user.full_name = full_name
        else:
            user = User(
                email=email,
                password_hash=None,
                full_name=full_name,
                avatar_url=picture,
                oauth_provider="linkedin",
                oauth_id=oauth_id,
                referral_code=generate_referral_code(),
                subscription_plan=SubscriptionPlan.FREE,
                role=UserRole.USER,
                is_active=True,
                is_verified=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            profile = UserProfile(user_id=user.id)
            db.add(profile)
            db.commit()
    else:
        user.last_login = datetime.utcnow()
        if picture and not user.avatar_url:
            user.avatar_url = picture
        db.commit()
        db.refresh(user)
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    fragment = urllib.parse.urlencode({
        "access_token": access_token,
        "refresh_token": refresh_token,
    })
    return RedirectResponse(url=f"{frontend_url}/login.html#oauth&{fragment}")
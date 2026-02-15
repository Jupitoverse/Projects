"""
Admin API - Monitoring, user management, content moderation.
All routes require Admin or Super Admin role.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel
from typing import Optional, List

from app.models.database import get_db
from app.models.user import User, UserRole, VerificationOtp
from app.models.company import Company
from app.models.job import Job
from app.models.resource import Resource
from app.models.referral import Referral
from app.models.review import Review
from app.core.dependencies import get_admin_user

router = APIRouter(dependencies=[Depends(get_admin_user)])


class StatsResponse(BaseModel):
    users_total: int
    users_by_role: dict
    companies_total: int
    jobs_total: int
    jobs_active: int
    resources_total: int
    referrals_total: int
    reviews_total: int


@router.get("/stats", response_model=StatsResponse)
async def admin_stats(db: Session = Depends(get_db)):
    """Dashboard stats for admin panel."""
    users_total = db.query(User).count()
    users_by_role = {}
    for r in UserRole:
        users_by_role[r.value] = db.query(User).filter(User.role == r).count()
    companies_total = db.query(Company).count()
    jobs_total = db.query(Job).count()
    jobs_active = db.query(Job).filter(Job.is_active == True).count()
    resources_total = db.query(Resource).count()
    referrals_total = db.query(Referral).count()
    reviews_total = db.query(Review).count()
    return StatsResponse(
        users_total=users_total,
        users_by_role=users_by_role,
        companies_total=companies_total,
        jobs_total=jobs_total,
        jobs_active=jobs_active,
        resources_total=resources_total,
        referrals_total=referrals_total,
        reviews_total=reviews_total,
    )


@router.get("/users")
async def admin_list_users(
    db: Session = Depends(get_db),
    role: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    q: Optional[str] = Query(None),
):
    """List users with optional role filter and search."""
    query = db.query(User)
    if role:
        try:
            r = UserRole(role)
            query = query.filter(User.role == r)
        except ValueError:
            pass
    if q:
        q = f"%{q}%"
        query = query.filter(or_(User.email.ilike(q), User.full_name.ilike(q)))
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "items": [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role.value if u.role else "user",
                "subscription_plan": u.subscription_plan.value if u.subscription_plan else "free",
                "is_active": u.is_active,
                "is_verified": u.is_verified,
                "created_at": u.created_at.isoformat() if u.created_at else None,
            }
            for u in users
        ],
    }


class UserUpdate(BaseModel):
    role: Optional[str] = None
    is_active: Optional[bool] = None


@router.patch("/users/{user_id}")
async def admin_update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    """Update user role or active status. Super admin only for role change to admin."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if data.role is not None:
        try:
            new_role = UserRole(data.role)
            if new_role in (UserRole.ADMIN, UserRole.SUPER_ADMIN) and current_user.role != UserRole.SUPER_ADMIN:
                raise HTTPException(status_code=403, detail="Only super admin can assign admin roles")
            user.role = new_role
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid role")
    if data.is_active is not None:
        user.is_active = data.is_active
    db.commit()
    db.refresh(user)
    return {"id": user.id, "role": user.role.value, "is_active": user.is_active}


@router.get("/jobs")
async def admin_list_jobs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List all jobs."""
    total = db.query(Job).count()
    jobs = db.query(Job).order_by(Job.id.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "items": [
            {
                "id": j.id,
                "title": j.title,
                "company_name": j.company_name,
                "is_active": getattr(j, "is_active", True),
            }
            for j in jobs
        ],
    }


@router.get("/companies")
async def admin_list_companies(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    """List all companies."""
    total = db.query(Company).count()
    companies = db.query(Company).order_by(Company.id.desc()).offset(skip).limit(limit).all()
    return {
        "total": total,
        "items": [
            {"id": c.id, "name": c.name, "website": getattr(c, "website", None)}
            for c in companies
        ],
    }


@router.get("/verification-otps")
async def admin_list_otps(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
):
    """Recent OTPs (for debugging)."""
    rows = db.query(VerificationOtp).order_by(VerificationOtp.created_at.desc()).limit(limit).all()
    return {
        "items": [
            {
                "id": r.id,
                "email_or_phone": r.email_or_phone,
                "purpose": r.purpose,
                "expires_at": r.expires_at.isoformat() if r.expires_at else None,
            }
            for r in rows
        ],
    }

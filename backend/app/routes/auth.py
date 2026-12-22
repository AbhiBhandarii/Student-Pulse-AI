import hashlib
import re
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.dependencies import get_current_user
from app.models.models import User, PasswordResetToken, StudentProfile, CareerGoal, ActivityLog
from app.schemas.schemas import UserCreate, UserLogin, Token, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=6)

def _normalize_college_id(name: str, college_id: str = "") -> str:
    if college_id and college_id.strip():
        return college_id.strip().lower().replace("www.", "")
    if name and name.strip():
        return re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")[:100]
    return ""

def _hash_reset_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    clean_email = user_in.email.lower().strip()
    clean_name = user_in.name.strip()

    if len(clean_name) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter your full name (at least 2 characters)."
        )
    if len(user_in.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long."
        )

    existing_user = db.query(User).filter(User.email == clean_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An account with email '{clean_email}' already exists. Please sign in or use Forgot Password to reset access."
        )

    user = User(
        name=clean_name,
        email=clean_email,
        password_hash=get_password_hash(user_in.password)
    )
    db.add(user)
    db.flush()

    college_name = (user_in.college or "").strip()
    college_id = _normalize_college_id(college_name, user_in.college_id or "")

    profile = StudentProfile(
        user_id=user.id,
        college=college_name,
        college_id=college_id,
        college_country=(user_in.college_country or "").strip(),
        college_website=(user_in.college_website or "").strip(),
        department=(user_in.department or "").strip(),
        degree=(user_in.degree or "").strip(),
        semester=(user_in.semester or "").strip(),
        graduation_year=user_in.graduation_year or 2026,
        career_interest=(user_in.career_interest or "Full Stack Developer").strip()
    )
    db.add(profile)

    db.add(CareerGoal(
        user_id=user.id,
        target_role=profile.career_interest,
        preferred_domain="Software Engineering"
    ))
    db.add(ActivityLog(
        user_id=user.id,
        activity_type="Auth",
        description="Registered student account and initialized profile."
    ))
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer", "user": user}

@router.post("/login", response_model=Token)
def login(login_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_in.email.lower().strip()).first()
    if not user or not verify_password(login_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password. If you forgot your password, use the Reset Password flow."
        )

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer", "user": user}

@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    clean_email = req.email.lower().strip()
    user = db.query(User).filter(User.email == clean_email).first()
    if not user:
        return {
            "message": "If an eligible student account matches that email, password reset instructions have been prepared.",
            "reset_token": None
        }

    # Invalidate older unused tokens
    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id,
        PasswordResetToken.used == False
    ).update({"used": True})

    raw_token = secrets.token_urlsafe(32)
    token_row = PasswordResetToken(
        user_id=user.id,
        token_hash=_hash_reset_token(raw_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        used=False
    )
    db.add(token_row)
    db.commit()

    return {
        "message": "Password reset token generated (valid for 30 minutes). Enter this token on the Reset Password form.",
        "reset_token": raw_token,
        "email": clean_email,
        "expires_in_minutes": 30
    }

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    if len(req.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 6 characters long."
        )

    t_hash = _hash_reset_token(req.token.strip())
    token_row = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == t_hash,
        PasswordResetToken.used == False
    ).first()

    if not token_row:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or already-used password reset token."
        )

    expires_at = token_row.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires_at:
        token_row.used = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token has expired. Please request a new one."
        )

    user = db.query(User).filter(User.id == token_row.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")

    user.password_hash = get_password_hash(req.new_password)
    token_row.used = True
    db.add(ActivityLog(
        user_id=user.id,
        activity_type="Auth",
        description="Successfully reset account password."
    ))
    db.commit()
    return {"message": "Password updated successfully! You can now sign in with your new password."}

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

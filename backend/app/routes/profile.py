import re
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import User, StudentProfile, CareerGoal, Certification, ActivityLog
from app.schemas.schemas import (
    ProfileResponse,
    ProfileUpdate,
    CertificationCreate,
    CertificationResponse,
)

router = APIRouter(prefix="/profile", tags=["Student Profile"])

def _build_profile_response(user: User, profile: StudentProfile) -> ProfileResponse:
    return ProfileResponse(
        id=profile.id,
        user_id=user.id,
        name=user.name,
        email=user.email,
        college=profile.college or "",
        college_id=profile.college_id or "",
        college_country=profile.college_country or "",
        college_website=profile.college_website or "",
        department=profile.department or "",
        degree=profile.degree or "",
        semester=profile.semester or "",
        graduation_year=profile.graduation_year,
        career_interest=profile.career_interest or "",
        bio=profile.bio or "",
        phone=profile.phone or "",
        created_at=profile.created_at,
        updated_at=profile.updated_at
    )

@router.get("", response_model=ProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(
            user_id=current_user.id,
            college="",
            college_id="",
            department="",
            degree="",
            semester="",
            graduation_year=2026,
            career_interest="Full Stack Developer"
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _build_profile_response(current_user, profile)

@router.put("", response_model=ProfileResponse)
def update_profile(
    profile_in: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)

    if profile_in.name is not None and profile_in.name.strip():
        current_user.name = profile_in.name.strip()

    if profile_in.college is not None:
        profile.college = profile_in.college.strip()
        if profile_in.college_id is None and profile.college:
            profile.college_id = re.sub(r"[^a-z0-9]+", "-", profile.college.lower()).strip("-")[:100]
    if profile_in.college_id is not None:
        profile.college_id = profile_in.college_id.strip().lower().replace("www.", "")
    if profile_in.college_country is not None:
        profile.college_country = profile_in.college_country.strip()
    if profile_in.college_website is not None:
        profile.college_website = profile_in.college_website.strip()
    if profile_in.department is not None:
        profile.department = profile_in.department.strip()
    if profile_in.degree is not None:
        profile.degree = profile_in.degree.strip()
    if profile_in.semester is not None:
        profile.semester = profile_in.semester.strip()
    if profile_in.graduation_year is not None:
        profile.graduation_year = profile_in.graduation_year
    if profile_in.career_interest is not None and profile_in.career_interest.strip():
        new_role = profile_in.career_interest.strip()
        profile.career_interest = new_role
        # Keep CareerGoal synchronized with profile career interest
        goal = db.query(CareerGoal).filter(CareerGoal.user_id == current_user.id).order_by(CareerGoal.created_at.desc()).first()
        if goal:
            goal.target_role = new_role
        else:
            db.add(CareerGoal(user_id=current_user.id, target_role=new_role, preferred_domain="Technology"))
    if profile_in.bio is not None:
        profile.bio = profile_in.bio.strip()
    if profile_in.phone is not None:
        profile.phone = profile_in.phone.strip()

    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Profile",
        description="Updated student profile information."
    ))
    db.commit()
    db.refresh(profile)
    return _build_profile_response(current_user, profile)

# --- Certifications CRUD ---
@router.get("/certifications", response_model=List[CertificationResponse])
def get_certifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Certification).filter(
        Certification.user_id == current_user.id
    ).order_by(Certification.created_at.desc()).all()

@router.post("/certifications", response_model=CertificationResponse, status_code=status.HTTP_201_CREATED)
def add_certification(
    cert_in: CertificationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cert = Certification(
        user_id=current_user.id,
        title=cert_in.title.strip(),
        issuing_organization=cert_in.issuing_organization.strip(),
        completion_date=(cert_in.completion_date or "").strip(),
        credential_url=(cert_in.credential_url or "").strip()
    )
    db.add(cert)
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Certification",
        description=f"Added certification '{cert.title}' from {cert.issuing_organization}."
    ))
    db.commit()
    db.refresh(cert)
    return cert

@router.delete("/certifications/{cert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_certification(
    cert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cert = db.query(Certification).filter(
        Certification.id == cert_id,
        Certification.user_id == current_user.id
    ).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certification not found.")
    db.delete(cert)
    db.commit()
    return None

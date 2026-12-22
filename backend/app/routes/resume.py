import json
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import (
    User, StudentProfile, StudentSkill, Project, Certification, AssessmentCertificate, ActivityLog
)
from app.services.ats_service import evaluate_resume_ats, extract_text_from_upload

router = APIRouter(prefix="/resume", tags=["Resume Builder & ATS Checker"])

class ResumeExtrasUpdate(BaseModel):
    masters_degree: Optional[str] = None
    cgpa: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_profile: Optional[str] = None
    achievements: Optional[str] = None
    experience: Optional[List[Dict[str, str]]] = None

class ATSCheckRequest(BaseModel):
    resume_text: str
    target_role: str = "Software Engineer"
    job_description: Optional[str] = ""

@router.get("/data")
def get_resume_auto_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    skills = db.query(StudentSkill).filter(StudentSkill.user_id == current_user.id).all()
    projects = db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.created_at.desc()).all()
    certs = db.query(Certification).filter(Certification.user_id == current_user.id).all()
    passed_certs = db.query(AssessmentCertificate).filter(
        AssessmentCertificate.user_id == current_user.id,
        AssessmentCertificate.passed == True
    ).all()

    experience = []
    if profile and profile.experience_json:
        try:
            experience = json.loads(profile.experience_json)
        except Exception:
            experience = []

    return {
        "name": current_user.name,
        "email": current_user.email,
        "phone": (profile.phone if profile else "") or "",
        "college": (profile.college if profile else "") or "",
        "department": (profile.department if profile else "") or "",
        "degree": (profile.degree if profile else "") or "",
        "masters_degree": (profile.masters_degree if profile else "") or "",
        "cgpa": (profile.cgpa if profile else "") or "",
        "graduation_year": profile.graduation_year if profile else 2026,
        "career_interest": (profile.career_interest if profile else "") or "Software Engineer",
        "bio": (profile.bio if profile else "") or "",
        "linkedin_url": (profile.linkedin_url if profile else "") or "",
        "github_profile": (profile.github_profile if profile else "") or "",
        "achievements": (profile.achievements if profile else "") or "",
        "experience": experience,
        "skills": [
            {
                "skill_name": s.skill.name if s.skill else "",
                "category": s.skill.category if s.skill else "",
                "level": s.self_reported_level,
                "assessment_score": s.assessment_score,
            }
            for s in skills if s.skill
        ],
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "description": p.description,
                "primary_language": p.primary_language or "",
                "technologies": p.technologies,
                "github_url": p.github_url or "",
                "live_url": p.live_url or "",
            }
            for p in projects
        ],
        "certifications": [
            {
                "title": c.title,
                "issuing_organization": c.issuing_organization,
                "completion_date": c.completion_date or "",
            }
            for c in certs
        ] + [
            {
                "title": f"{pc.category} Verified Assessment ({pc.score}/{pc.total_questions})",
                "issuing_organization": f"StudentPulse AI • ID {pc.cert_code}",
                "completion_date": pc.issued_at.strftime("%Y-%m"),
            }
            for pc in passed_certs
        ],
    }

@router.put("/extras")
def save_resume_extras(
    extras: ResumeExtrasUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)

    if extras.masters_degree is not None:
        profile.masters_degree = extras.masters_degree.strip()
    if extras.cgpa is not None:
        profile.cgpa = extras.cgpa.strip()
    if extras.linkedin_url is not None:
        profile.linkedin_url = extras.linkedin_url.strip()
    if extras.github_profile is not None:
        profile.github_profile = extras.github_profile.strip()
    if extras.achievements is not None:
        profile.achievements = extras.achievements.strip()
    if extras.experience is not None:
        profile.experience_json = json.dumps(extras.experience)

    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Resume",
        description="Updated resume details (degree/experience/links)."
    ))
    db.commit()
    return {"message": "Resume details saved."}

@router.post("/ats-check")
def check_ats_score(
    req: ATSCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not req.resume_text or len(req.resume_text.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please paste at least 20 characters of resume text to run the ATS check."
        )
    result = evaluate_resume_ats(
        resume_text=req.resume_text,
        target_role=req.target_role,
        job_description=req.job_description or ""
    )
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="ATS Check",
        description=f"Ran ATS resume audit for '{req.target_role}': scored {result['ats_score']}/100."
    ))
    db.commit()
    return result

@router.post("/ats-upload")
async def upload_and_check_ats(
    file: UploadFile = File(...),
    target_role: str = Form("Software Engineer"),
    job_description: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File must be smaller than 5 MB.")
    extracted = extract_text_from_upload(file.filename or "resume.txt", raw)
    result = evaluate_resume_ats(
        resume_text=extracted,
        target_role=target_role,
        job_description=job_description
    )
    result["filename"] = file.filename
    result["extracted_preview"] = extracted[:400]
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="ATS Check",
        description=f"Uploaded '{file.filename}' for ATS audit: scored {result['ats_score']}/100."
    ))
    db.commit()
    return result

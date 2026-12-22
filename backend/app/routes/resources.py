from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import User, Resource, CareerGoal
from app.services.project_recommendation import get_recommended_projects
from app.services.youtube_service import fetch_youtube_playlists

router = APIRouter(prefix="/resources", tags=["Embedded Learning Resources & Project Recommendations"])

@router.get("")
def get_all_resources(
    skill: Optional[str] = None,
    youtube_only: bool = Query(default=False),
    db: Session = Depends(get_db)
):
    query = db.query(Resource)
    if skill:
        term = f"%{skill.strip()}%"
        query = query.filter(
            (Resource.skill_name.ilike(term)) |
            (Resource.title.ilike(term)) |
            (Resource.instructor.ilike(term))
        )
    if youtube_only:
        query = query.filter(Resource.is_youtube == True)
    return query.order_by(Resource.is_youtube.desc(), Resource.skill_name.asc()).all()

@router.get("/youtube")
async def get_youtube_for_skill(skill: str = Query(..., min_length=1)):
    """Uses YouTube Data API v3 when YOUTUBE_API_KEY is configured, else curated educator playlists."""
    return await fetch_youtube_playlists(skill_name=skill)

@router.get("/projects")
def get_project_recommendations(
    role: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    target_role = role
    if not target_role:
        goal = db.query(CareerGoal).filter(CareerGoal.user_id == current_user.id).order_by(CareerGoal.created_at.desc()).first()
        target_role = goal.target_role if goal else "Full Stack Developer"

    projects = get_recommended_projects(target_role)
    return {
        "target_role": target_role,
        "recommendations": projects,
        "is_fallback": False
    }

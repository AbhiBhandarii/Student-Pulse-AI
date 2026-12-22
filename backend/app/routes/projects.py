from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import User, Project, ActivityLog

router = APIRouter(prefix="/projects", tags=["Projects"])

class ProjectCreateV3(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: str
    primary_language: Optional[str] = ""
    technologies: str
    github_url: Optional[str] = ""
    live_url: Optional[str] = ""
    status: Optional[str] = "Completed"

class ProjectUpdateV3(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    primary_language: Optional[str] = None
    technologies: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    status: Optional[str] = None

def _ser(p: Project):
    return {
        "id": p.id,
        "user_id": p.user_id,
        "title": p.title,
        "description": p.description,
        "primary_language": p.primary_language or "",
        "technologies": p.technologies,
        "github_url": p.github_url or "",
        "live_url": p.live_url or "",
        "status": p.status,
        "created_at": p.created_at,
    }

@router.get("")
def get_my_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.created_at.desc()).all()
    return [_ser(p) for p in rows]

@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(
    proj_in: ProjectCreateV3,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = Project(
        user_id=current_user.id,
        title=proj_in.title.strip(),
        description=proj_in.description.strip(),
        primary_language=(proj_in.primary_language or "").strip(),
        technologies=proj_in.technologies.strip(),
        github_url=(proj_in.github_url or "").strip(),
        live_url=(proj_in.live_url or "").strip(),
        status=proj_in.status or "Completed"
    )
    db.add(project)
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Project",
        description=f"Added project '{project.title}' ({project.primary_language or project.technologies})."
    ))
    db.commit()
    db.refresh(project)
    return _ser(project)

@router.put("/{id}")
def update_project(
    id: int,
    proj_in: ProjectUpdateV3,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    if proj_in.title is not None:
        project.title = proj_in.title.strip()
    if proj_in.description is not None:
        project.description = proj_in.description.strip()
    if proj_in.primary_language is not None:
        project.primary_language = proj_in.primary_language.strip()
    if proj_in.technologies is not None:
        project.technologies = proj_in.technologies.strip()
    if proj_in.github_url is not None:
        project.github_url = proj_in.github_url.strip()
    if proj_in.live_url is not None:
        project.live_url = proj_in.live_url.strip()
    if proj_in.status is not None:
        project.status = proj_in.status

    db.commit()
    db.refresh(project)
    return _ser(project)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    db.delete(project)
    db.commit()
    return None

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import (
    User, Skill, StudentSkill, DesiredSkill, StudentProfile, PeerConnection, ActivityLog
)
from app.schemas.schemas import (
    SkillResponse,
    StudentSkillResponse,
    StudentSkillCreate,
    StudentSkillUpdate
)
from app.services.youtube_service import get_embedded_learning_bundle

router = APIRouter(prefix="/skills", tags=["Skills"])

class DesiredSkillCreate(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = "Technical"
    goal_note: Optional[str] = ""

def _to_response(us: StudentSkill) -> StudentSkillResponse:
    return StudentSkillResponse(
        id=us.id,
        skill_id=us.skill_id,
        skill_name=us.skill.name if us.skill else "Unknown",
        category=us.skill.category if us.skill else "General",
        self_reported_level=us.self_reported_level,
        assessment_score=us.assessment_score,
        is_shareable=True if us.is_shareable is None else bool(us.is_shareable),
        learning_note=us.learning_note or "",
        updated_at=us.updated_at
    )

@router.get("", response_model=List[SkillResponse])
def get_all_skills(db: Session = Depends(get_db)):
    return db.query(Skill).order_by(Skill.category, Skill.name).all()

@router.get("/my-skills", response_model=List[StudentSkillResponse])
def get_my_skills(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_skills = db.query(StudentSkill).filter(StudentSkill.user_id == current_user.id).all()
    return [_to_response(us) for us in user_skills]

@router.post("/my-skills", response_model=StudentSkillResponse, status_code=status.HTTP_201_CREATED)
def add_my_skill(
    skill_in: StudentSkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cleaned_name = skill_in.skill_name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Skill name cannot be empty.")

    skill = db.query(Skill).filter(Skill.name.ilike(cleaned_name)).first()
    if not skill:
        skill = Skill(
            name=cleaned_name,
            category=skill_in.category or "Technical",
            description=f"Skill added by student: {cleaned_name}"
        )
        db.add(skill)
        db.flush()

    user_skill = db.query(StudentSkill).filter(
        StudentSkill.user_id == current_user.id,
        StudentSkill.skill_id == skill.id
    ).first()

    if user_skill:
        user_skill.self_reported_level = skill_in.self_reported_level
        if skill_in.is_shareable is not None:
            user_skill.is_shareable = bool(skill_in.is_shareable)
        if skill_in.learning_note is not None:
            user_skill.learning_note = skill_in.learning_note.strip()
    else:
        user_skill = StudentSkill(
            user_id=current_user.id,
            skill_id=skill.id,
            self_reported_level=skill_in.self_reported_level,
            is_shareable=True if skill_in.is_shareable is None else bool(skill_in.is_shareable),
            learning_note=(skill_in.learning_note or "").strip()
        )
        db.add(user_skill)

    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Skill",
        description=f"Added skill '{skill.name}' ({skill_in.self_reported_level})."
    ))
    db.commit()
    db.refresh(user_skill)
    return _to_response(user_skill)

@router.put("/my-skills/{id}", response_model=StudentSkillResponse)
def update_my_skill(
    id: int,
    skill_update: StudentSkillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_skill = db.query(StudentSkill).filter(
        StudentSkill.id == id,
        StudentSkill.user_id == current_user.id
    ).first()

    if not user_skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student skill not found.")

    if skill_update.self_reported_level is not None:
        user_skill.self_reported_level = skill_update.self_reported_level
    if skill_update.is_shareable is not None:
        user_skill.is_shareable = bool(skill_update.is_shareable)
    if skill_update.learning_note is not None:
        user_skill.learning_note = skill_update.learning_note.strip()

    db.commit()
    db.refresh(user_skill)
    return _to_response(user_skill)

@router.delete("/my-skills/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_skill(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_skill = db.query(StudentSkill).filter(
        StudentSkill.id == id,
        StudentSkill.user_id == current_user.id
    ).first()
    if not user_skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student skill not found.")
    db.delete(user_skill)
    db.commit()
    return None

# --- Skills I Want to Learn (Integrated Dashboard My Skills + Peer Skill-Swap Matching) ---
@router.get("/want-to-learn")
def get_want_to_learn(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    my_profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    my_college = (my_profile.college_id or "").strip().lower() if my_profile else ""
    my_dept = (my_profile.department or "").strip().lower() if my_profile else ""

    rows = db.query(DesiredSkill).filter(DesiredSkill.user_id == current_user.id).order_by(DesiredSkill.created_at.desc()).all()

    # Pre-fetch existing connections for status badge
    conns = db.query(PeerConnection).filter(
        (PeerConnection.requester_id == current_user.id) | (PeerConnection.receiver_id == current_user.id)
    ).all()
    conn_map: Dict[int, Dict[str, Any]] = {}
    for c in conns:
        other_id = c.receiver_id if c.requester_id == current_user.id else c.requester_id
        conn_map[other_id] = {"connection_id": c.id, "status": c.status, "is_requester": c.requester_id == current_user.id}

    output = []
    for ds in rows:
        bundle = get_embedded_learning_bundle(ds.skill_name)

        # Match peers in SAME COLLEGE and SAME DEPARTMENT/BRANCH who HAVE this skill!
        matching_peers = []
        if my_college:
            peer_profiles_q = db.query(StudentProfile).filter(
                StudentProfile.college_id == my_college,
                StudentProfile.user_id != current_user.id
            )
            if my_dept:
                peer_profiles_q = peer_profiles_q.filter(StudentProfile.department.ilike(my_dept))
            peer_profiles = peer_profiles_q.all()

            term = ds.skill_name.strip().lower()
            for pp in peer_profiles:
                u = pp.user
                if not u:
                    continue
                peer_skills = db.query(StudentSkill).filter(
                    StudentSkill.user_id == u.id,
                    StudentSkill.is_shareable == True
                ).all()
                hit = next(
                    (ps for ps in peer_skills if ps.skill and (term in ps.skill.name.lower() or ps.skill.name.lower() in term)),
                    None
                )
                if hit:
                    cinfo = conn_map.get(u.id)
                    matching_peers.append({
                        "user_id": u.id,
                        "name": u.name,
                        "department": pp.department or pp.degree or "",
                        "semester": pp.semester or "",
                        "skill_name": hit.skill.name,
                        "level": hit.self_reported_level,
                        "assessment_score": hit.assessment_score,
                        "learning_note": hit.learning_note or "",
                        "connection_status": cinfo["status"] if cinfo else None,
                        "connection_id": cinfo["connection_id"] if cinfo else None,
                    })

        output.append({
            "id": ds.id,
            "skill_name": ds.skill_name,
            "category": ds.category,
            "goal_note": ds.goal_note or "",
            "docs": bundle["docs"],
            "playlists": bundle["playlists"],
            "youtube_search_url": bundle["youtube_search_url"],
            "matching_peers": matching_peers,
        })

    return output

@router.post("/want-to-learn", status_code=status.HTTP_201_CREATED)
def add_want_to_learn(
    item: DesiredSkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cleaned = item.skill_name.strip()
    existing = db.query(DesiredSkill).filter(
        DesiredSkill.user_id == current_user.id,
        DesiredSkill.skill_name.ilike(cleaned)
    ).first()
    if existing:
        existing.goal_note = (item.goal_note or "").strip()
        db.commit()
        db.refresh(existing)
        return {"id": existing.id, "skill_name": existing.skill_name, "category": existing.category, "goal_note": existing.goal_note or ""}

    row = DesiredSkill(
        user_id=current_user.id,
        skill_name=cleaned,
        category=item.category or "Technical",
        goal_note=(item.goal_note or "").strip()
    )
    db.add(row)
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Skill Goal",
        description=f"Added '{cleaned}' to Skills I Want to Learn."
    ))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "skill_name": row.skill_name, "category": row.category, "goal_note": row.goal_note or ""}

@router.delete("/want-to-learn/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_want_to_learn(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = db.query(DesiredSkill).filter(
        DesiredSkill.id == id,
        DesiredSkill.user_id == current_user.id
    ).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Desired skill not found.")
    db.delete(row)
    db.commit()
    return None

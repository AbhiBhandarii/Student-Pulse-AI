import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import User, Skill, StudentSkill, SkillGapAnalysis, ActivityLog
from app.schemas.schemas import SkillGapRequest
from app.services.skill_gap import analyze_skill_gap
from app.services.assessment_bank import start_mastery_check, score_mastery_check
from app.services.youtube_service import get_embedded_learning_bundle

router = APIRouter(prefix="/analysis", tags=["Skill Gap Analysis"])

class MasteryStartRequest(BaseModel):
    skill_name: str

class MasteryAnswer(BaseModel):
    question_id: int
    selected_answer: str

class MasterySubmitRequest(BaseModel):
    skill_name: str
    answers: List[MasteryAnswer]

@router.post("/skill-gap")
async def generate_skill_gap_analysis(
    request: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    analysis_data = await analyze_skill_gap(
        user_id=current_user.id,
        target_role=request.target_role,
        db=db
    )
    # Attach embedded Docs + YouTube playlists to every skill item
    for bucket in ["strong_skills", "improving_skills", "missing_skills"]:
        for item in analysis_data.get(bucket, []):
            bundle = get_embedded_learning_bundle(item["skill_name"])
            item["docs"] = bundle["docs"]
            item["recommended_videos"] = bundle["playlists"]
            item["youtube_search_url"] = bundle["youtube_search_url"]

    analysis_data["created_at"] = datetime.now(timezone.utc)
    return analysis_data

@router.get("/skill-gap/history")
def get_analysis_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.query(SkillGapAnalysis).filter(
        SkillGapAnalysis.user_id == current_user.id
    ).order_by(SkillGapAnalysis.created_at.desc()).limit(10).all()

    results = []
    for r in records:
        try:
            data = json.loads(r.analysis_json)
            data["id"] = r.id
            data["created_at"] = r.created_at
            results.append(data)
        except Exception:
            continue
    return results

@router.post("/mastery-check/start")
def start_skill_mastery_check(
    req: MasteryStartRequest,
    current_user: User = Depends(get_current_user)
):
    """Starts a mandatory 10-question HARD verification check before promoting a skill to Strong Skills."""
    questions = start_mastery_check(req.skill_name)
    return {
        "skill_name": req.skill_name,
        "difficulty": "Hard",
        "total_questions": len(questions),
        "pass_required": 7,
        "questions": questions
    }

@router.post("/mastery-check/submit")
def submit_skill_mastery_check(
    req: MasterySubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not req.answers:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please answer the mastery questions.")

    result = score_mastery_check(req.skill_name, [a.model_dump() for a in req.answers])
    bundle = get_embedded_learning_bundle(req.skill_name)
    result["docs"] = bundle["docs"]
    result["playlists"] = bundle["playlists"]
    result["youtube_search_url"] = bundle["youtube_search_url"]

    # Find or create skill record
    skill = db.query(Skill).filter(Skill.name.ilike(req.skill_name.strip())).first()
    if not skill:
        skill = Skill(name=req.skill_name.strip(), category="Technical", description=f"Skill verified via mastery check.")
        db.add(skill)
        db.flush()

    ss = db.query(StudentSkill).filter(
        StudentSkill.user_id == current_user.id,
        StudentSkill.skill_id == skill.id
    ).first()

    if result["passed"]:
        if ss:
            ss.self_reported_level = "Advanced"
            ss.assessment_score = max(ss.assessment_score or 0.0, result["percentage"])
            ss.mastery_verified = True
        else:
            ss = StudentSkill(
                user_id=current_user.id,
                skill_id=skill.id,
                self_reported_level="Advanced",
                assessment_score=result["percentage"],
                mastery_verified=True,
                is_shareable=True
            )
            db.add(ss)
        db.add(ActivityLog(
            user_id=current_user.id,
            activity_type="Mastery Verified",
            description=f"Passed 10-question HARD mastery check for '{req.skill_name}' ({result['score']}/{result['total']}) and promoted to Strong Skills!"
        ))
        result["message"] = f"Awesome! You passed ({result['score']}/{result['total']}). '{req.skill_name}' has been promoted to Strong Skills."
    else:
        if ss:
            ss.assessment_score = result["percentage"]
            ss.mastery_verified = False
        else:
            db.add(StudentSkill(
                user_id=current_user.id,
                skill_id=skill.id,
                self_reported_level="Beginner",
                assessment_score=result["percentage"],
                mastery_verified=False,
                is_shareable=True
            ))
        db.add(ActivityLog(
            user_id=current_user.id,
            activity_type="Mastery Check",
            description=f"Attempted HARD mastery check for '{req.skill_name}' ({result['score']}/{result['total']}). Review weak concepts before retrying."
        ))
        result["message"] = f"Scored {result['score']}/{result['total']}. Need at least 7/10 to promote '{req.skill_name}' to Strong Skills — review the highlighted topics below!"

    db.commit()
    return result

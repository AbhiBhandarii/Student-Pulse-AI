from typing import Dict, Any, List
from urllib.parse import quote_plus
from sqlalchemy.orm import Session
from app.models.models import (
    StudentSkill,
    RoleSkillRequirement,
    SkillGapAnalysis,
    Resource,
    ActivityLog
)
from app.services.ai_service import ai_service
import json

LEVEL_WEIGHTS = {
    "beginner": 1,
    "intermediate": 2,
    "advanced": 3
}

def _get_videos_for_skill(skill_name: str, db: Session) -> List[Dict[str, Any]]:
    yt_rows = db.query(Resource).filter(
        Resource.is_youtube == True,
        Resource.skill_name.ilike(f"%{skill_name}%")
    ).limit(2).all()

    if yt_rows:
        return [
            {
                "title": r.title,
                "url": r.url,
                "instructor": r.instructor or "Verified Instructor",
                "language": r.language or "English",
                "is_curated": True
            }
            for r in yt_rows
        ]

    return [
        {
            "title": f"Search YouTube Playlists: {skill_name}",
            "url": f"https://www.youtube.com/results?search_query={quote_plus(skill_name + ' full course playlist')}",
            "instructor": "YouTube Search",
            "language": "Multiple",
            "is_curated": False
        }
    ]

async def analyze_skill_gap(user_id: int, target_role: str, db: Session) -> Dict[str, Any]:
    requirements = db.query(RoleSkillRequirement).filter(
        RoleSkillRequirement.role_name == target_role
    ).all()

    if not requirements:
        requirements = db.query(RoleSkillRequirement).filter(
            RoleSkillRequirement.role_name == "Software Engineer"
        ).all()
        target_role = "Software Engineer"

    student_skills = db.query(StudentSkill).filter(
        StudentSkill.user_id == user_id
    ).all()

    student_skill_map = {}
    for ss in student_skills:
        skill_name = ss.skill.name if ss.skill else ""
        if skill_name:
            student_skill_map[skill_name.lower()] = ss

    strong_skills = []
    improving_skills = []
    missing_skills = []

    total_req_points = 0.0
    student_points = 0.0

    for req in requirements:
        req_name = req.skill_name
        req_level_num = LEVEL_WEIGHTS.get(req.required_level.lower(), 2)
        priority_weight = 1.5 if req.priority.lower() == "high" else (1.0 if req.priority.lower() == "medium" else 0.8)

        total_req_points += req_level_num * priority_weight

        student_record = student_skill_map.get(req_name.lower())
        videos = _get_videos_for_skill(req_name, db)

        if student_record:
            st_level = student_record.self_reported_level
            st_level_num = LEVEL_WEIGHTS.get(st_level.lower(), 1)
            verified_score = student_record.assessment_score

            is_verified_strong = verified_score is not None and verified_score >= 70.0
            is_level_sufficient = st_level_num >= req_level_num

            if is_verified_strong or (verified_score is None and is_level_sufficient):
                strong_skills.append({
                    "skill_name": req_name,
                    "category": req.category,
                    "status": "Strong",
                    "student_level": st_level,
                    "required_level": req.required_level,
                    "priority": req.priority,
                    "assessment_score": verified_score,
                    "gap_reason": (
                        f"Verified assessment score ({verified_score}%) meets target threshold."
                        if is_verified_strong
                        else "Self-reported proficiency meets requirement (take assessment to verify)."
                    ),
                    "recommended_videos": videos
                })
                student_points += req_level_num * priority_weight
            else:
                reason = (
                    f"Verified assessment score ({verified_score}%) is below 70% target."
                    if verified_score is not None
                    else f"Current level ({st_level}) is below target requirement ({req.required_level})."
                )
                improving_skills.append({
                    "skill_name": req_name,
                    "category": req.category,
                    "status": "Needs Improvement",
                    "student_level": st_level,
                    "required_level": req.required_level,
                    "priority": req.priority,
                    "assessment_score": verified_score,
                    "gap_reason": reason,
                    "recommended_videos": videos
                })
                student_points += min(st_level_num, req_level_num * 0.7) * priority_weight
        else:
            missing_skills.append({
                "skill_name": req_name,
                "category": req.category,
                "status": "Missing",
                "student_level": None,
                "required_level": req.required_level,
                "priority": req.priority,
                "assessment_score": None,
                "gap_reason": "No self-reported or assessment evidence recorded.",
                "recommended_videos": videos
            })

    readiness = 0.0
    if total_req_points > 0:
        readiness = round(min(100.0, (student_points / total_req_points) * 100), 1)

    strong_names = [s["skill_name"] for s in strong_skills]
    improving_names = [s["skill_name"] for s in improving_skills]
    missing_names = [s["skill_name"] for s in missing_skills]

    ai_result = await ai_service.explain_skill_gap(target_role, strong_names, improving_names, missing_names)
    insights = ai_result.get("insights", "")
    is_fallback = ai_result.get("is_fallback", False) or not ai_service.is_available

    analysis_payload = {
        "target_role": target_role,
        "readiness_percentage": readiness,
        "total_required_skills": len(requirements),
        "strong_skills": strong_skills,
        "improving_skills": improving_skills,
        "missing_skills": missing_skills,
        "ai_insights": insights,
        "is_fallback": is_fallback
    }

    new_analysis = SkillGapAnalysis(
        user_id=user_id,
        target_role=target_role,
        analysis_json=json.dumps(analysis_payload)
    )
    db.add(new_analysis)

    log = ActivityLog(
        user_id=user_id,
        activity_type="Skill Gap",
        description=f"Generated skill gap analysis for target role '{target_role}' with {readiness}% readiness."
    )
    db.add(log)
    db.commit()

    return analysis_payload

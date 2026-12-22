from datetime import datetime, timezone
from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import (
    User,
    StudentProfile,
    StudentSkill,
    DesiredSkill,
    Assessment,
    AssessmentCertificate,
    Project,
    CareerGoal,
    LearningRoadmap,
    RoadmapNodeProgress,
    InterviewSession,
    PeerConnection,
    ActivityLog
)

router = APIRouter(prefix="/dashboard", tags=["Career Readiness Dashboard"])

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

@router.get("/summary")
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    skills = db.query(StudentSkill).filter(StudentSkill.user_id == current_user.id).all()
    want_skills = db.query(DesiredSkill).filter(DesiredSkill.user_id == current_user.id).all()
    assessments = db.query(Assessment).filter(Assessment.user_id == current_user.id).all()
    certs = db.query(AssessmentCertificate).filter(AssessmentCertificate.user_id == current_user.id, AssessmentCertificate.passed == True).all()
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    interviews = db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).all()
    goal = db.query(CareerGoal).filter(CareerGoal.user_id == current_user.id).order_by(CareerGoal.created_at.desc()).first()
    roadmap = db.query(LearningRoadmap).filter(LearningRoadmap.user_id == current_user.id).order_by(LearningRoadmap.created_at.desc()).first()
    node_done = db.query(RoadmapNodeProgress).filter(
        RoadmapNodeProgress.user_id == current_user.id,
        RoadmapNodeProgress.status == "Done"
    ).all()
    recent_logs = db.query(ActivityLog).filter(ActivityLog.user_id == current_user.id).order_by(ActivityLog.created_at.desc()).limit(8).all()
    connections_count = db.query(PeerConnection).filter(
        ((PeerConnection.requester_id == current_user.id) | (PeerConnection.receiver_id == current_user.id)),
        PeerConnection.status == "Accepted"
    ).count()

    campus_peers_count = 0
    if profile and profile.college_id:
        q = db.query(StudentProfile).filter(
            StudentProfile.college_id == profile.college_id,
            StudentProfile.user_id != current_user.id
        )
        if profile.department:
            q = q.filter(StudentProfile.department.ilike(profile.department))
        campus_peers_count = q.count()

    # Profile completion (strictly from saved data)
    completion_points = 0
    max_points = 7
    if profile:
        if profile.college and len(profile.college.strip()) > 1:
            completion_points += 1
        if profile.department and len(profile.department.strip()) > 1:
            completion_points += 1
        if profile.degree and len(profile.degree.strip()) > 1:
            completion_points += 1
        if profile.semester and len(profile.semester.strip()) > 0:
            completion_points += 1
        if profile.career_interest and len(profile.career_interest.strip()) > 1:
            completion_points += 1
        if profile.bio and len(profile.bio.strip()) > 5:
            completion_points += 1
        if profile.phone and len(profile.phone.strip()) > 5:
            completion_points += 1
    profile_completion = round((completion_points / max_points) * 100, 1)

    total_skills = len(skills)
    verified_skills = sum(1 for s in skills if s.assessment_score is not None and s.assessment_score >= 60.0)
    total_assessments = len(assessments)
    avg_assessment_score = round(sum(a.percentage for a in assessments) / total_assessments, 1) if total_assessments > 0 else 0.0

    roadmap_progress = 0.0
    if roadmap and roadmap.tasks:
        completed_tasks = sum(1 for t in roadmap.tasks if t.status == "Completed")
        roadmap_progress = round((completed_tasks / len(roadmap.tasks)) * 100, 1)
    elif node_done:
        roadmap_progress = min(100.0, round(len(node_done) * 16.7, 1))

    skill_evidence = min(30.0, (total_skills * 5.0) + (verified_skills * 5.0))
    assess_evidence = min(30.0, (avg_assessment_score / 100.0) * 30.0)
    roadmap_evidence = (roadmap_progress / 100.0) * 20.0
    project_evidence = min(20.0, len(projects) * 10.0)
    career_readiness = round(skill_evidence + assess_evidence + roadmap_evidence + project_evidence, 1)

    # Clear Bar / Progress Chart Data (replaces radar/spider chart!)
    level_score = {"beginner": 35, "intermediate": 70, "advanced": 95}
    skills_overview = [
        {
            "skill": s.skill.name if s.skill else "Skill",
            "category": s.skill.category if s.skill else "General",
            "self_reported": level_score.get((s.self_reported_level or "beginner").lower(), 35),
            "verified": float(s.assessment_score) if s.assessment_score is not None else 0.0,
            "level_label": s.self_reported_level,
            "mastery_verified": bool(s.mastery_verified),
        }
        for s in skills
    ]

    # Monthly & Yearly Progress strictly aggregated from REAL saved records
    now = datetime.now(timezone.utc)
    monthly_buckets = defaultdict(lambda: {"activities": 0, "assessments": 0, "avg_score_sum": 0.0, "score_count": 0, "projects": 0})
    yearly_buckets = defaultdict(lambda: {"activities": 0, "assessments": 0, "projects": 0, "skills": 0})

    for a in assessments:
        dt = a.completed_at
        if dt:
            if dt.year == now.year:
                m = dt.month
                monthly_buckets[m]["assessments"] += 1
                monthly_buckets[m]["activities"] += 1
                monthly_buckets[m]["avg_score_sum"] += float(a.percentage)
                monthly_buckets[m]["score_count"] += 1
            yearly_buckets[dt.year]["assessments"] += 1
            yearly_buckets[dt.year]["activities"] += 1

    for p in projects:
        dt = p.created_at
        if dt:
            if dt.year == now.year:
                monthly_buckets[dt.month]["projects"] += 1
                monthly_buckets[dt.month]["activities"] += 1
            yearly_buckets[dt.year]["projects"] += 1
            yearly_buckets[dt.year]["activities"] += 1

    for s in skills:
        dt = s.updated_at
        if dt:
            if dt.year == now.year:
                monthly_buckets[dt.month]["activities"] += 1
            yearly_buckets[dt.year]["skills"] += 1
            yearly_buckets[dt.year]["activities"] += 1

    for iv in interviews:
        dt = iv.created_at
        if dt:
            if dt.year == now.year:
                monthly_buckets[dt.month]["activities"] += 1
            yearly_buckets[dt.year]["activities"] += 1

    for n in node_done:
        dt = n.updated_at
        if dt:
            if dt.year == now.year:
                monthly_buckets[dt.month]["activities"] += 1
            yearly_buckets[dt.year]["activities"] += 1

    # Last 6 months ending at current month
    monthly_progress = []
    for offset in range(5, -1, -1):
        m_idx = ((now.month - 1 - offset) % 12) + 1
        b = monthly_buckets[m_idx]
        avg_s = round(b["avg_score_sum"] / b["score_count"], 1) if b["score_count"] > 0 else 0.0
        monthly_progress.append({
            "label": MONTH_NAMES[m_idx - 1],
            "activities": b["activities"],
            "assessments": b["assessments"],
            "avg_score": avg_s,
            "projects": b["projects"],
        })

    # Years spanning current year - 2 .. current year
    years = sorted(set(list(yearly_buckets.keys()) + [now.year - 2, now.year - 1, now.year]))
    yearly_progress = [
        {
            "label": str(y),
            "activities": yearly_buckets[y]["activities"],
            "assessments": yearly_buckets[y]["assessments"],
            "projects": yearly_buckets[y]["projects"],
            "skills": yearly_buckets[y]["skills"],
        }
        for y in years
    ]

    target_role = goal.target_role if goal else (profile.career_interest if profile and profile.career_interest else "Full Stack Developer")
    if not profile or not profile.college_id:
        recommended_action = {
            "title": "Select Your Real College & Department",
            "description": "Link your college and branch in Profile to match with same-department peers.",
            "action_url": "/profile",
            "action_text": "Link College"
        }
    elif total_skills == 0 and len(want_skills) == 0:
        recommended_action = {
            "title": "Add Skills You Have & Want to Learn",
            "description": "Use the My Skills module below to match with classmates and unlock YouTube playlists.",
            "action_url": "/dashboard#my-skills",
            "action_text": "Add Skills"
        }
    elif total_assessments == 0:
        recommended_action = {
            "title": "Earn Your First Verified Certificate",
            "description": "Attempt a 50-question randomized assessment (score 40/50 to pass and share on LinkedIn/X).",
            "action_url": "/assessments",
            "action_text": "Start Assessment"
        }
    elif len(projects) == 0:
        recommended_action = {
            "title": "Build a Portfolio Project",
            "description": f"Pick a Beginner, Intermediate, or Advanced project blueprint for {target_role}.",
            "action_url": "/projects",
            "action_text": "Browse Projects"
        }
    else:
        recommended_action = {
            "title": "Check Resume ATS Score",
            "description": "Auto-generate your student resume from saved data and optimize it for ATS parsers.",
            "action_url": "/resume",
            "action_text": "Open Resume Studio"
        }

    return {
        "student_name": current_user.name,
        "target_role": target_role,
        "college_name": (profile.college if profile else "") or "",
        "college_id": (profile.college_id if profile else "") or "",
        "department": (profile.department if profile else "") or "",
        "campus_peers_count": campus_peers_count,
        "connections_count": connections_count,
        "certificates_earned": len(certs),
        "profile_completion_percentage": profile_completion,
        "career_readiness_score": career_readiness,
        "total_skills": total_skills,
        "want_to_learn_count": len(want_skills),
        "verified_skills": verified_skills,
        "assessments_completed": total_assessments,
        "average_assessment_score": avg_assessment_score,
        "projects_count": len(projects),
        "roadmap_progress_percentage": roadmap_progress,
        "skills_overview": skills_overview,
        "monthly_progress": monthly_progress,
        "yearly_progress": yearly_progress,
        "recent_activities": [
            {
                "id": log.id,
                "activity_type": log.activity_type,
                "description": log.description,
                "created_at": log.created_at
            }
            for log in recent_logs
        ],
        "recommended_next_action": recommended_action
    }

import secrets
import json
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import (
    User,
    Assessment,
    AssessmentCertificate,
    Skill,
    StudentSkill,
    ActivityLog
)
from app.schemas.schemas import (
    AssessmentQuestionResponse,
    AssessmentSubmit,
)
from app.services.assessment_bank import (
    get_randomized_assessment,
    evaluate_generated_answers,
)

router = APIRouter(prefix="/assessments", tags=["Assessments"])

ALL_CATEGORIES = [
    "Programming Skills",
    "Data Structures and Algorithms",
    "Database Management",
    "Operating Systems",
    "Computer Networks",
    "Web Development",
    "Software Engineering",
    "Artificial Intelligence / Machine Learning",
    "Communication Skills",
    "Problem-Solving"
]

PASS_THRESHOLD = 40
TOTAL_QUESTIONS_TARGET = 50

@router.get("/categories")
def get_categories():
    return ALL_CATEGORIES

@router.get("/questions", response_model=List[AssessmentQuestionResponse])
def get_assessment_questions(
    category: str = Query(...),
    count: int = Query(default=TOTAL_QUESTIONS_TARGET, ge=1, le=50),
):
    """Returns 50 uniquely shuffled, topic-relevant questions (with shuffled options) on every call."""
    qs = get_randomized_assessment(category=category, count=count)
    return [
        AssessmentQuestionResponse(
            id=q["id"],
            category=q["category"],
            skill_tag=q["skill_tag"],
            question_text=q["question_text"],
            options=q["options"],
            difficulty=q["difficulty"]
        )
        for q in qs
    ]

@router.post("/submit")
def submit_assessment(
    submission: AssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not submission.answers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assessment submission contains no answers."
        )

    evaluated = evaluate_generated_answers(
        category=submission.category,
        answers=[a.model_dump() for a in submission.answers]
    )
    valid_count = evaluated["valid_count"]
    correct_count = evaluated["correct_count"]
    skill_performance = evaluated["skill_performance"]
    question_review = evaluated["question_review"]

    # Fallback if an older test submitted DB-seeded question IDs
    if valid_count == 0:
        from app.models.models import AssessmentQuestion
        for ans in submission.answers:
            q = db.query(AssessmentQuestion).filter(AssessmentQuestion.id == ans.question_id).first()
            if not q:
                continue
            valid_count += 1
            is_ok = ans.selected_answer.strip().lower() == q.correct_answer.strip().lower()
            if is_ok:
                correct_count += 1
            tag = q.skill_tag
            skill_performance.setdefault(tag, {"correct": 0, "total": 0})
            skill_performance[tag]["total"] += 1
            if is_ok:
                skill_performance[tag]["correct"] += 1
            question_review.append({
                "question_id": q.id,
                "skill_tag": tag,
                "question_text": q.question_text,
                "selected_answer": ans.selected_answer,
                "correct_answer": q.correct_answer,
                "is_correct": is_ok,
                "explanation": q.explanation or ""
            })

    if valid_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid question IDs found in submission."
        )

    percentage = round((correct_count / valid_count) * 100, 1)
    passed = (correct_count >= PASS_THRESHOLD) if valid_count >= TOTAL_QUESTIONS_TARGET else (percentage >= 80.0)
    status_label = "Passed" if passed else "Better Luck Next Time"

    assessment = Assessment(
        user_id=current_user.id,
        category=submission.category,
        total_questions=valid_count,
        score=correct_count,
        percentage=percentage
    )
    db.add(assessment)
    db.flush()

    cert_code = f"SP-{secrets.token_hex(4).upper()}"
    cert = AssessmentCertificate(
        cert_code=cert_code,
        user_id=current_user.id,
        assessment_id=assessment.id,
        student_name=current_user.name,
        category=submission.category,
        score=correct_count,
        total_questions=valid_count,
        percentage=percentage,
        passed=passed,
        status_label=status_label
    )
    db.add(cert)

    # Sync verified assessment_score into StudentSkill
    for skill_name, perf in skill_performance.items():
        skill_pct = round((perf["correct"] / perf["total"]) * 100, 1)
        skill = db.query(Skill).filter(Skill.name.ilike(skill_name.strip())).first()
        if not skill:
            skill = db.query(Skill).filter(Skill.name.ilike(f"%{skill_name.strip()}%")).first()
        if skill:
            ss = db.query(StudentSkill).filter(
                StudentSkill.user_id == current_user.id,
                StudentSkill.skill_id == skill.id
            ).first()
            if ss:
                ss.assessment_score = skill_pct
                if passed and skill_pct >= 80.0:
                    ss.mastery_verified = True
            else:
                db.add(StudentSkill(
                    user_id=current_user.id,
                    skill_id=skill.id,
                    self_reported_level="Intermediate" if skill_pct >= 60 else "Beginner",
                    assessment_score=skill_pct,
                    is_shareable=True,
                    mastery_verified=(passed and skill_pct >= 80.0)
                ))

    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Assessment",
        description=f"Completed '{submission.category}' assessment: {correct_count}/{valid_count} ({percentage}%) — {status_label}."
    ))
    db.commit()
    db.refresh(assessment)
    db.refresh(cert)

    return {
        "id": assessment.id,
        "category": assessment.category,
        "total_questions": assessment.total_questions,
        "score": assessment.score,
        "percentage": assessment.percentage,
        "passed": passed,
        "pass_threshold": PASS_THRESHOLD if valid_count >= TOTAL_QUESTIONS_TARGET else int(round(valid_count * 0.8)),
        "completed_at": assessment.completed_at,
        "certificate": {
            "cert_code": cert.cert_code,
            "student_name": cert.student_name,
            "category": cert.category,
            "score": cert.score,
            "total_questions": cert.total_questions,
            "percentage": cert.percentage,
            "passed": cert.passed,
            "status_label": cert.status_label,
            "issued_at": cert.issued_at,
        },
        "breakdown": {
            "score": correct_count,
            "total": valid_count,
            "percentage": percentage,
            "skill_breakdown": {
                k: {
                    "correct": v["correct"],
                    "total": v["total"],
                    "percentage": round((v["correct"] / v["total"]) * 100, 1)
                }
                for k, v in skill_performance.items()
            },
            "question_review": question_review
        }
    }

@router.get("/results")
def get_assessment_results(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assessments = db.query(Assessment).filter(
        Assessment.user_id == current_user.id
    ).order_by(Assessment.completed_at.desc()).all()

    results = []
    for a in assessments:
        cert = db.query(AssessmentCertificate).filter(AssessmentCertificate.assessment_id == a.id).first()
        results.append({
            "id": a.id,
            "category": a.category,
            "total_questions": a.total_questions,
            "score": a.score,
            "percentage": a.percentage,
            "passed": cert.passed if cert else (a.percentage >= 80.0),
            "status_label": cert.status_label if cert else ("Passed" if a.percentage >= 80.0 else "Better Luck Next Time"),
            "cert_code": cert.cert_code if cert else None,
            "completed_at": a.completed_at,
            "breakdown": {"score": a.score, "total": a.total_questions, "percentage": a.percentage}
        })
    return results

@router.get("/certificates")
def get_my_certificates(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    certs = db.query(AssessmentCertificate).filter(
        AssessmentCertificate.user_id == current_user.id
    ).order_by(AssessmentCertificate.issued_at.desc()).all()
    return [
        {
            "cert_code": c.cert_code,
            "student_name": c.student_name,
            "category": c.category,
            "score": c.score,
            "total_questions": c.total_questions,
            "percentage": c.percentage,
            "passed": c.passed,
            "status_label": c.status_label,
            "issued_at": c.issued_at,
        }
        for c in certs
    ]

@router.get("/certificates/{cert_code}")
def get_public_certificate(cert_code: str, db: Session = Depends(get_db)):
    cert = db.query(AssessmentCertificate).filter(AssessmentCertificate.cert_code == cert_code.strip().upper()).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found.")
    return {
        "cert_code": cert.cert_code,
        "student_name": cert.student_name,
        "category": cert.category,
        "score": cert.score,
        "total_questions": cert.total_questions,
        "percentage": cert.percentage,
        "passed": cert.passed,
        "status_label": cert.status_label,
        "issued_at": cert.issued_at,
    }

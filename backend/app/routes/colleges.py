import re
from collections import Counter
from typing import List, Optional, Dict, Any
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.models import (
    User,
    StudentProfile,
    StudentSkill,
    DesiredSkill,
    PeerConnection,
    Project,
    AssessmentCertificate,
    PeerLearningPost,
    PeerLearningUpvote,
    PeerLearningComment,
    ActivityLog,
)
from pydantic import BaseModel
from app.schemas.schemas import (
    CollegeSearchItem,
    CampusOverviewResponse,
    CampusPeerItem,
    PeerSkillBadge,
    PeerPostCreate,
    PeerPostResponse,
    PeerCommentCreate,
    PeerCommentResponse,
)

router = APIRouter(tags=["Colleges & Campus Peer Hub"])

# Curated fallback list of real Indian & global universities (used if external Hipolabs API is unreachable or missing a college)
CURATED_COLLEGES = [
    {"name": "KIET Group of Institutions, Ghaziabad", "country": "India", "domain": "kiet.edu", "website": "https://www.kiet.edu", "state_province": "Uttar Pradesh"},
    {"name": "Indian Institute of Technology Delhi", "country": "India", "domain": "iitd.ac.in", "website": "https://home.iitd.ac.in", "state_province": "Delhi"},
    {"name": "Indian Institute of Technology Bombay", "country": "India", "domain": "iitb.ac.in", "website": "https://www.iitb.ac.in", "state_province": "Maharashtra"},
    {"name": "Indian Institute of Technology Kanpur", "country": "India", "domain": "iitk.ac.in", "website": "https://www.iitk.ac.in", "state_province": "Uttar Pradesh"},
    {"name": "Indian Institute of Technology Madras", "country": "India", "domain": "iitm.ac.in", "website": "https://www.iitm.ac.in", "state_province": "Tamil Nadu"},
    {"name": "Indian Institute of Technology Roorkee", "country": "India", "domain": "iitr.ac.in", "website": "https://www.iitr.ac.in", "state_province": "Uttarakhand"},
    {"name": "National Institute of Technology Tiruchirappalli", "country": "India", "domain": "nitt.edu", "website": "https://www.nitt.edu", "state_province": "Tamil Nadu"},
    {"name": "National Institute of Technology Karnataka", "country": "India", "domain": "nitk.ac.in", "website": "https://www.nitk.ac.in", "state_province": "Karnataka"},
    {"name": "Delhi Technological University", "country": "India", "domain": "dtu.ac.in", "website": "https://www.dtu.ac.in", "state_province": "Delhi"},
    {"name": "Netaji Subhas University of Technology", "country": "India", "domain": "nsut.ac.in", "website": "https://www.nsut.ac.in", "state_province": "Delhi"},
    {"name": "IIIT Hyderabad", "country": "India", "domain": "iiit.ac.in", "website": "https://www.iiit.ac.in", "state_province": "Telangana"},
    {"name": "IIIT Delhi", "country": "India", "domain": "iiitd.ac.in", "website": "https://www.iiitd.ac.in", "state_province": "Delhi"},
    {"name": "BITS Pilani", "country": "India", "domain": "bits-pilani.ac.in", "website": "https://www.bits-pilani.ac.in", "state_province": "Rajasthan"},
    {"name": "Vellore Institute of Technology", "country": "India", "domain": "vit.ac.in", "website": "https://vit.ac.in", "state_province": "Tamil Nadu"},
    {"name": "SRM Institute of Science and Technology", "country": "India", "domain": "srmist.edu.in", "website": "https://www.srmist.edu.in", "state_province": "Tamil Nadu"},
    {"name": "AKGEC Ghaziabad (Ajay Kumar Garg Engineering College)", "country": "India", "domain": "akgec.ac.in", "website": "https://www.akgec.ac.in", "state_province": "Uttar Pradesh"},
    {"name": "ABES Engineering College, Ghaziabad", "country": "India", "domain": "abes.ac.in", "website": "https://www.abes.ac.in", "state_province": "Uttar Pradesh"},
    {"name": "Galgotias University", "country": "India", "domain": "galgotiasuniversity.edu.in", "website": "https://www.galgotiasuniversity.edu.in", "state_province": "Uttar Pradesh"},
    {"name": "JSS Academy of Technical Education, Noida", "country": "India", "domain": "jssaten.ac.in", "website": "https://jssaten.ac.in", "state_province": "Uttar Pradesh"},
    {"name": "Massachusetts Institute of Technology", "country": "United States", "domain": "mit.edu", "website": "https://web.mit.edu", "state_province": "Massachusetts"},
    {"name": "Stanford University", "country": "United States", "domain": "stanford.edu", "website": "https://www.stanford.edu", "state_province": "California"},
    {"name": "Harvard University", "country": "United States", "domain": "harvard.edu", "website": "https://www.harvard.edu", "state_province": "Massachusetts"},
]

def _slugify_college_id(name: str, domain: str = "") -> str:
    if domain and domain.strip():
        return domain.strip().lower().replace("www.", "")
    cleaned = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return cleaned[:100] or "unknown-college"

@router.get("/colleges/search", response_model=List[CollegeSearchItem])
async def search_colleges(
    q: str = Query(..., min_length=2, description="College or university name query"),
    country: Optional[str] = Query(default="", description="Optional country filter, e.g. India")
):
    query = q.strip()
    results: List[CollegeSearchItem] = []
    seen_ids = set()

    # 1. Query real Hipolabs Universities API
    try:
        params = {"name": query}
        if country and country.strip():
            params["country"] = country.strip()
        async with httpx.AsyncClient(timeout=4.5) as client:
            resp = await client.get("http://universities.hipolabs.com/search", params=params)
            if resp.status_code == 200:
                payload = resp.json()
                for item in payload[:20]:
                    name = item.get("name", "").strip()
                    if not name:
                        continue
                    domains = item.get("domains") or []
                    web_pages = item.get("web_pages") or []
                    domain = domains[0].strip().lower() if domains else ""
                    website = web_pages[0].strip() if web_pages else ""
                    cid = _slugify_college_id(name, domain)
                    if cid in seen_ids:
                        continue
                    seen_ids.add(cid)
                    results.append(CollegeSearchItem(
                        college_id=cid,
                        name=name,
                        country=item.get("country") or "",
                        domain=domain,
                        website=website,
                        state_province=item.get("state-province") or "",
                        source="hipolabs_api"
                    ))
    except Exception:
        # Graceful fallback to curated directory if network/API times out
        pass

    # 2. Merge matching curated real colleges (especially Indian AKTU/NIT/IIT institutes)
    ql = query.lower()
    cl = (country or "").strip().lower()
    for c in CURATED_COLLEGES:
        if cl and cl not in c["country"].lower():
            continue
        if ql in c["name"].lower() or ql in c["domain"].lower() or ql in (c.get("state_province") or "").lower():
            cid = _slugify_college_id(c["name"], c["domain"])
            if cid in seen_ids:
                continue
            seen_ids.add(cid)
            results.append(CollegeSearchItem(
                college_id=cid,
                name=c["name"],
                country=c["country"],
                domain=c["domain"],
                website=c["website"],
                state_province=c.get("state_province") or "",
                source="curated_directory"
            ))

    return results[:25]


def _get_user_college_profile(user: User, db: Session) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not profile:
        profile = StudentProfile(user_id=user.id, college="", college_id="", department="")
        db.add(profile)
        db.commit()
        db.refresh(profile)
    # Backfill college_id if user has college name but no college_id yet
    if profile.college and not profile.college_id:
        profile.college_id = _slugify_college_id(profile.college)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("/campus/peers", response_model=CampusOverviewResponse)
def get_campus_peers(
    department: Optional[str] = Query(default=""),
    skill: Optional[str] = Query(default=""),
    q: Optional[str] = Query(default=""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_profile = _get_user_college_profile(current_user, db)
    if not my_profile.college_id:
        return CampusOverviewResponse(
            college_id="",
            college_name=my_profile.college or "",
            college_country=my_profile.college_country or "",
            college_website=my_profile.college_website or "",
            total_students=0,
            departments=[],
            top_skills=[],
            peers=[]
        )

    all_campus_profiles = (
        db.query(StudentProfile)
        .filter(StudentProfile.college_id == my_profile.college_id)
        .all()
    )

    dept_counter = Counter()
    skill_counter = Counter()
    all_peer_items: List[CampusPeerItem] = []

    dept_filter = (department or "").strip().lower()
    skill_filter = (skill or "").strip().lower()
    search_filter = (q or "").strip().lower()

    for prof in all_campus_profiles:
        u = prof.user
        if not u:
            continue
        dept_label = (prof.department or "").strip() or (prof.degree or "").strip() or "General"
        dept_counter[dept_label] += 1

        # Only expose skills marked shareable (and never expose private email/phone)
        user_skills = (
            db.query(StudentSkill)
            .filter(StudentSkill.user_id == u.id, StudentSkill.is_shareable == True)
            .all()
        )
        shared_badges: List[PeerSkillBadge] = []
        for us in user_skills:
            if not us.skill:
                continue
            skill_counter[us.skill.name] += 1
            shared_badges.append(PeerSkillBadge(
                skill_name=us.skill.name,
                category=us.skill.category,
                self_reported_level=us.self_reported_level,
                assessment_score=us.assessment_score,
                learning_note=us.learning_note or ""
            ))

        # Apply optional filters
        if dept_filter and dept_label.lower() != dept_filter:
            continue
        if skill_filter and not any(skill_filter in b.skill_name.lower() for b in shared_badges):
            continue
        if search_filter:
            haystack = " ".join([
                u.name,
                dept_label,
                prof.career_interest or "",
                " ".join(b.skill_name for b in shared_badges)
            ]).lower()
            if search_filter not in haystack:
                continue

        projects_count = db.query(Project).filter(Project.user_id == u.id).count()
        posts_count = db.query(PeerLearningPost).filter(PeerLearningPost.user_id == u.id).count()

        all_peer_items.append(CampusPeerItem(
            user_id=u.id,
            name=u.name,
            department=dept_label,
            degree=prof.degree or "",
            semester=prof.semester or "",
            graduation_year=prof.graduation_year,
            career_interest=prof.career_interest or "",
            bio=prof.bio or "",
            shared_skills=shared_badges,
            projects_count=projects_count,
            posts_count=posts_count,
            is_me=(u.id == current_user.id)
        ))

    # Sort current user first, then peers with most shared skills
    all_peer_items.sort(key=lambda p: (not p.is_me, -len(p.shared_skills), p.name.lower()))

    return CampusOverviewResponse(
        college_id=my_profile.college_id,
        college_name=my_profile.college or my_profile.college_id,
        college_country=my_profile.college_country or "",
        college_website=my_profile.college_website or "",
        total_students=len(all_campus_profiles),
        departments=[{"department": k, "count": v} for k, v in dept_counter.most_common()],
        top_skills=[{"skill_name": k, "count": v} for k, v in skill_counter.most_common(12)],
        peers=all_peer_items
    )


def _serialize_post(post: PeerLearningPost, current_user_id: int, db: Session) -> PeerPostResponse:
    author_prof = db.query(StudentProfile).filter(StudentProfile.user_id == post.user_id).first()
    has_upvoted = db.query(PeerLearningUpvote).filter(
        PeerLearningUpvote.post_id == post.id,
        PeerLearningUpvote.user_id == current_user_id
    ).first() is not None

    comments_out = []
    for c in sorted(post.comments or [], key=lambda x: x.created_at):
        c_prof = db.query(StudentProfile).filter(StudentProfile.user_id == c.user_id).first()
        comments_out.append(PeerCommentResponse(
            id=c.id,
            user_id=c.user_id,
            author_name=c.author.name if c.author else "Student",
            author_department=(c_prof.department or c_prof.degree or "Student") if c_prof else "Student",
            body=c.body,
            created_at=c.created_at
        ))

    return PeerPostResponse(
        id=post.id,
        user_id=post.user_id,
        author_name=post.author.name if post.author else "Student",
        author_department=post.department or ((author_prof.department or author_prof.degree) if author_prof else ""),
        author_semester=(author_prof.semester if author_prof else "") or "",
        college_id=post.college_id,
        skill_tag=post.skill_tag,
        post_type=post.post_type,
        title=post.title,
        content=post.content,
        resource_url=post.resource_url or "",
        upvotes=post.upvotes,
        has_upvoted=has_upvoted,
        is_author=(post.user_id == current_user_id),
        comments=comments_out,
        created_at=post.created_at
    )


@router.get("/campus/posts", response_model=List[PeerPostResponse])
def get_campus_posts(
    department: Optional[str] = Query(default=""),
    skill: Optional[str] = Query(default=""),
    post_type: Optional[str] = Query(default=""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_profile = _get_user_college_profile(current_user, db)
    if not my_profile.college_id:
        return []

    query = db.query(PeerLearningPost).filter(PeerLearningPost.college_id == my_profile.college_id)
    if department and department.strip():
        query = query.filter(PeerLearningPost.department.ilike(f"%{department.strip()}%"))
    if skill and skill.strip():
        query = query.filter(PeerLearningPost.skill_tag.ilike(f"%{skill.strip()}%"))
    if post_type and post_type.strip() and post_type.strip() != "All":
        query = query.filter(PeerLearningPost.post_type == post_type.strip())

    posts = query.order_by(PeerLearningPost.created_at.desc()).limit(50).all()
    return [_serialize_post(p, current_user.id, db) for p in posts]


@router.post("/campus/posts", response_model=PeerPostResponse, status_code=status.HTTP_201_CREATED)
def create_campus_post(
    post_in: PeerPostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_profile = _get_user_college_profile(current_user, db)
    if not my_profile.college_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please select your real college in Profile before sharing with campus peers."
        )

    post = PeerLearningPost(
        user_id=current_user.id,
        college_id=my_profile.college_id,
        department=(my_profile.department or my_profile.degree or "General").strip(),
        skill_tag=post_in.skill_tag.strip(),
        post_type=post_in.post_type.strip() or "Tip",
        title=post_in.title.strip(),
        content=post_in.content.strip(),
        resource_url=(post_in.resource_url or "").strip(),
        upvotes=0
    )
    db.add(post)
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Campus",
        description=f"Shared '{post.title}' ({post.skill_tag}) with {my_profile.college or my_profile.college_id} peers."
    ))
    db.commit()
    db.refresh(post)
    return _serialize_post(post, current_user.id, db)


@router.post("/campus/posts/{post_id}/upvote", response_model=PeerPostResponse)
def toggle_post_upvote(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_profile = _get_user_college_profile(current_user, db)
    post = db.query(PeerLearningPost).filter(
        PeerLearningPost.id == post_id,
        PeerLearningPost.college_id == my_profile.college_id
    ).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campus post not found.")

    existing = db.query(PeerLearningUpvote).filter(
        PeerLearningUpvote.post_id == post.id,
        PeerLearningUpvote.user_id == current_user.id
    ).first()

    if existing:
        db.delete(existing)
        post.upvotes = max(0, post.upvotes - 1)
    else:
        db.add(PeerLearningUpvote(post_id=post.id, user_id=current_user.id))
        post.upvotes += 1

    db.commit()
    db.refresh(post)
    return _serialize_post(post, current_user.id, db)


@router.post("/campus/posts/{post_id}/comments", response_model=PeerPostResponse, status_code=status.HTTP_201_CREATED)
def add_post_comment(
    post_id: int,
    comment_in: PeerCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_profile = _get_user_college_profile(current_user, db)
    post = db.query(PeerLearningPost).filter(
        PeerLearningPost.id == post_id,
        PeerLearningPost.college_id == my_profile.college_id
    ).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campus post not found.")

    db.add(PeerLearningComment(
        post_id=post.id,
        user_id=current_user.id,
        body=comment_in.body.strip()
    ))
    db.commit()
    db.refresh(post)
    return _serialize_post(post, current_user.id, db)


@router.delete("/campus/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_campus_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    post = db.query(PeerLearningPost).filter(
        PeerLearningPost.id == post_id,
        PeerLearningPost.user_id == current_user.id
    ).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campus post not found.")
    db.delete(post)
    db.commit()
    return None


# --- Public Peer Profile & Persistent Peer Connections (Same College & Dept/Branch) ---
class ConnectRequest(BaseModel):
    skill_context: Optional[str] = ""
    message: Optional[str] = ""

class ConnectionUpdateRequest(BaseModel):
    status: str  # Accepted, Declined

@router.get("/peers/connections")
def list_my_connections(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rows = db.query(PeerConnection).filter(
        (PeerConnection.requester_id == current_user.id) |
        (PeerConnection.receiver_id == current_user.id)
    ).order_by(PeerConnection.created_at.desc()).all()

    out = []
    for c in rows:
        other_id = c.receiver_id if c.requester_id == current_user.id else c.requester_id
        other_user = db.query(User).filter(User.id == other_id).first()
        other_prof = db.query(StudentProfile).filter(StudentProfile.user_id == other_id).first()
        if not other_user:
            continue
        out.append({
            "id": c.id,
            "peer_id": other_user.id,
            "peer_name": other_user.name,
            "department": (other_prof.department or other_prof.degree or "") if other_prof else "",
            "college": (other_prof.college or "") if other_prof else "",
            "skill_context": c.skill_context or "",
            "message": c.message or "",
            "status": c.status,
            "direction": "sent" if c.requester_id == current_user.id else "received",
            "created_at": c.created_at,
        })
    return out

@router.get("/peers/{user_id}")
def get_public_peer_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    my_prof = _get_user_college_profile(current_user, db)
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found.")

    target_prof = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    # Respect college scope when viewing another student
    if user_id != current_user.id and my_prof.college_id and target_prof and target_prof.college_id:
        if my_prof.college_id.lower() != target_prof.college_id.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Peer profiles are scoped to your college community.")

    skills_have = db.query(StudentSkill).filter(
        StudentSkill.user_id == user_id,
        StudentSkill.is_shareable == True
    ).all()
    skills_want = db.query(DesiredSkill).filter(DesiredSkill.user_id == user_id).all()
    projects = db.query(Project).filter(Project.user_id == user_id).order_by(Project.created_at.desc()).all()
    passed_certs = db.query(AssessmentCertificate).filter(
        AssessmentCertificate.user_id == user_id,
        AssessmentCertificate.passed == True
    ).all()

    conn = db.query(PeerConnection).filter(
        ((PeerConnection.requester_id == current_user.id) & (PeerConnection.receiver_id == user_id)) |
        ((PeerConnection.requester_id == user_id) & (PeerConnection.receiver_id == current_user.id))
    ).first()

    return {
        "user_id": target_user.id,
        "name": target_user.name,
        "college": (target_prof.college or "") if target_prof else "",
        "college_id": (target_prof.college_id or "") if target_prof else "",
        "department": (target_prof.department or target_prof.degree or "") if target_prof else "",
        "degree": (target_prof.degree or "") if target_prof else "",
        "semester": (target_prof.semester or "") if target_prof else "",
        "graduation_year": target_prof.graduation_year if target_prof else 2026,
        "career_interest": (target_prof.career_interest or "") if target_prof else "",
        "bio": (target_prof.bio or "") if target_prof else "",
        "linkedin_url": (target_prof.linkedin_url or "") if target_prof else "",
        "github_profile": (target_prof.github_profile or "") if target_prof else "",
        "is_me": user_id == current_user.id,
        "connection": {
            "id": conn.id,
            "status": conn.status,
            "direction": "sent" if conn.requester_id == current_user.id else "received",
        } if conn else None,
        "skills_have": [
            {
                "skill_name": s.skill.name if s.skill else "",
                "category": s.skill.category if s.skill else "",
                "level": s.self_reported_level,
                "assessment_score": s.assessment_score,
                "mastery_verified": bool(s.mastery_verified),
                "learning_note": s.learning_note or "",
            }
            for s in skills_have if s.skill
        ],
        "skills_want": [
            {
                "skill_name": ds.skill_name,
                "category": ds.category,
                "goal_note": ds.goal_note or "",
            }
            for ds in skills_want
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
                "status": p.status,
            }
            for p in projects
        ],
        "certificates": [
            {
                "cert_code": c.cert_code,
                "category": c.category,
                "score": c.score,
                "total_questions": c.total_questions,
                "issued_at": c.issued_at,
            }
            for c in passed_certs
        ],
    }

@router.post("/peers/{user_id}/connect", status_code=status.HTTP_201_CREATED)
def send_peer_connect(
    user_id: int,
    req: ConnectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot connect with yourself.")

    my_prof = _get_user_college_profile(current_user, db)
    other_prof = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not other_prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Peer profile not found.")

    if my_prof.college_id and other_prof.college_id and my_prof.college_id.lower() != other_prof.college_id.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only connect with peers from your college.")

    existing = db.query(PeerConnection).filter(
        ((PeerConnection.requester_id == current_user.id) & (PeerConnection.receiver_id == user_id)) |
        ((PeerConnection.requester_id == user_id) & (PeerConnection.receiver_id == current_user.id))
    ).first()
    if existing:
        return {"id": existing.id, "status": existing.status, "message": f"Connection already {existing.status.lower()}."}

    conn = PeerConnection(
        requester_id=current_user.id,
        receiver_id=user_id,
        college_id=my_prof.college_id or other_prof.college_id or "",
        skill_context=(req.skill_context or "").strip(),
        message=(req.message or f"Hi! I'd love to swap skills around {req.skill_context or 'tech'}.").strip(),
        status="Pending"
    )
    db.add(conn)
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type="Peer Match",
        description=f"Sent skill-swap connection request for '{req.skill_context or 'learning'}'."
    ))
    db.commit()
    db.refresh(conn)
    return {"id": conn.id, "status": conn.status, "message": "Connection request sent!"}

@router.put("/peers/connections/{connection_id}")
def respond_peer_connection(
    connection_id: int,
    req: ConnectionUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if req.status not in {"Accepted", "Declined"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status must be Accepted or Declined.")

    conn = db.query(PeerConnection).filter(
        PeerConnection.id == connection_id,
        PeerConnection.receiver_id == current_user.id
    ).first()
    if not conn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection request not found.")
    conn.status = req.status
    db.commit()
    return {"id": conn.id, "status": conn.status}

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    skills = relationship("StudentSkill", back_populates="user", cascade="all, delete-orphan")
    desired_skills = relationship("DesiredSkill", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="user", cascade="all, delete-orphan")
    certificates = relationship("AssessmentCertificate", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="user", cascade="all, delete-orphan")
    career_goals = relationship("CareerGoal", back_populates="user", cascade="all, delete-orphan")
    skill_gap_analyses = relationship("SkillGapAnalysis", back_populates="user", cascade="all, delete-orphan")
    learning_roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    interview_sessions = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")
    peer_posts = relationship("PeerLearningPost", back_populates="author", cascade="all, delete-orphan")
    peer_comments = relationship("PeerLearningComment", back_populates="author", cascade="all, delete-orphan")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash = Column(String(128), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    college = Column(String(200), default="", nullable=False)
    college_id = Column(String(120), index=True, default="", nullable=True)
    college_country = Column(String(100), default="", nullable=True)
    college_website = Column(String(255), default="", nullable=True)
    department = Column(String(120), index=True, default="", nullable=True)
    degree = Column(String(100), default="", nullable=False)
    masters_degree = Column(String(150), default="", nullable=True)
    cgpa = Column(String(30), default="", nullable=True)
    semester = Column(String(50), default="", nullable=False)
    graduation_year = Column(Integer, default=2026, nullable=False)
    career_interest = Column(String(150), default="", nullable=False)
    bio = Column(Text, default="", nullable=True)
    phone = Column(String(50), default="", nullable=True)
    linkedin_url = Column(String(255), default="", nullable=True)
    github_profile = Column(String(255), default="", nullable=True)
    experience_json = Column(Text, default="[]", nullable=True)
    achievements = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="profile")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(100), index=True, nullable=False)
    description = Column(Text, default="", nullable=True)


class StudentSkill(Base):
    __tablename__ = "student_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    self_reported_level = Column(String(50), default="Beginner", nullable=False)
    assessment_score = Column(Float, nullable=True)
    is_shareable = Column(Boolean, default=True, nullable=False)
    mastery_verified = Column(Boolean, default=False, nullable=False)
    learning_note = Column(Text, default="", nullable=True)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="skills")
    skill = relationship("Skill")


class DesiredSkill(Base):
    __tablename__ = "desired_skills"
    __table_args__ = (UniqueConstraint("user_id", "skill_name", name="uq_user_desired_skill"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    skill_name = Column(String(100), index=True, nullable=False)
    category = Column(String(100), default="Technical", nullable=False)
    goal_note = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="desired_skills")


class PeerConnection(Base):
    __tablename__ = "peer_connections"
    __table_args__ = (UniqueConstraint("requester_id", "receiver_id", name="uq_peer_connection"),)

    id = Column(Integer, primary_key=True, index=True)
    requester_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    college_id = Column(String(120), index=True, default="", nullable=False)
    skill_context = Column(String(120), default="", nullable=True)
    message = Column(Text, default="", nullable=True)
    status = Column(String(30), default="Pending", nullable=False)  # Pending, Accepted, Declined
    created_at = Column(DateTime, default=utc_now, nullable=False)


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), index=True, nullable=False)
    skill_tag = Column(String(100), index=True, nullable=False)
    question_text = Column(Text, nullable=False)
    options_json = Column(Text, nullable=False)
    correct_answer = Column(String(255), nullable=False)
    explanation = Column(Text, default="", nullable=True)
    difficulty = Column(String(50), default="Intermediate", nullable=False)


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    category = Column(String(100), nullable=False)
    total_questions = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)
    percentage = Column(Float, nullable=False)
    completed_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="assessments")
    answers = relationship("AssessmentAnswer", back_populates="assessment", cascade="all, delete-orphan")


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), index=True, nullable=False)
    question_id = Column(Integer, ForeignKey("assessment_questions.id"), nullable=False)
    selected_answer = Column(String(255), nullable=False)
    is_correct = Column(Boolean, nullable=False)

    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("AssessmentQuestion")


class AssessmentCertificate(Base):
    __tablename__ = "assessment_certificates"

    id = Column(Integer, primary_key=True, index=True)
    cert_code = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="SET NULL"), nullable=True)
    student_name = Column(String(120), nullable=False)
    category = Column(String(120), nullable=False)
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    percentage = Column(Float, nullable=False)
    passed = Column(Boolean, default=False, nullable=False)
    status_label = Column(String(60), nullable=False)  # Passed / Better Luck Next Time
    issued_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="certificates")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    primary_language = Column(String(80), default="", nullable=True)
    technologies = Column(String(300), nullable=False)
    github_url = Column(String(255), default="", nullable=True)
    live_url = Column(String(255), default="", nullable=True)
    status = Column(String(50), default="Completed", nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="projects")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    issuing_organization = Column(String(200), nullable=False)
    completion_date = Column(String(50), default="", nullable=True)
    credential_url = Column(String(255), default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="certifications")


class CareerGoal(Base):
    __tablename__ = "career_goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    target_role = Column(String(100), nullable=False)
    preferred_domain = Column(String(100), default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="career_goals")


class RoleSkillRequirement(Base):
    __tablename__ = "role_skill_requirements"

    id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String(100), index=True, nullable=False)
    skill_name = Column(String(100), nullable=False)
    required_level = Column(String(50), default="Intermediate", nullable=False)
    priority = Column(String(50), default="High", nullable=False)
    category = Column(String(100), default="Technical", nullable=False)


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    career_goal_id = Column(Integer, ForeignKey("career_goals.id", ondelete="SET NULL"), nullable=True)
    target_role = Column(String(100), nullable=False)
    analysis_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="skill_gap_analyses")


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    target_role = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="learning_roadmaps")
    tasks = relationship("RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), index=True, nullable=False)
    phase = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String(50), default="High", nullable=False)
    duration_weeks = Column(Integer, default=1, nullable=False)
    resources_json = Column(Text, default="[]", nullable=False)
    due_date = Column(String(50), default="", nullable=True)
    status = Column(String(50), default="Pending", nullable=False)

    roadmap = relationship("LearningRoadmap", back_populates="tasks")


class RoadmapNodeProgress(Base):
    __tablename__ = "roadmap_node_progress"
    __table_args__ = (UniqueConstraint("user_id", "skill_key", "node_id", name="uq_user_skill_node"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    skill_key = Column(String(100), index=True, nullable=False)
    node_id = Column(String(100), nullable=False)
    status = Column(String(30), default="Not Started", nullable=False)  # Not Started, In Progress, Done
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    category = Column(String(100), nullable=False)
    target_role = Column(String(100), nullable=False)
    difficulty = Column(String(50), default="0-1 yrs", nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="interview_sessions")
    responses = relationship("InterviewResponse", back_populates="session", cascade="all, delete-orphan")


class InterviewResponse(Base):
    __tablename__ = "interview_responses"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), index=True, nullable=False)
    question = Column(Text, nullable=False)
    student_answer = Column(Text, nullable=False)
    feedback = Column(Text, nullable=False)
    score = Column(Float, default=0.0, nullable=False)
    strengths = Column(Text, default="", nullable=True)
    missing_concepts = Column(Text, default="", nullable=True)
    improved_answer = Column(Text, default="", nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    session = relationship("InterviewSession", back_populates="responses")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    activity_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    user = relationship("User", back_populates="activity_logs")


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    skill_category = Column(String(100), index=True, nullable=False)
    skill_name = Column(String(100), index=True, nullable=False)
    resource_type = Column(String(100), nullable=False)
    url = Column(String(255), nullable=False)
    difficulty = Column(String(50), default="Beginner", nullable=False)
    description = Column(Text, nullable=False)
    instructor = Column(String(120), default="", nullable=True)
    language = Column(String(50), default="English", nullable=True)
    is_youtube = Column(Boolean, default=False, nullable=False)


class PeerLearningPost(Base):
    __tablename__ = "peer_learning_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    college_id = Column(String(120), index=True, nullable=False)
    department = Column(String(120), default="", nullable=True)
    skill_tag = Column(String(100), index=True, nullable=False)
    post_type = Column(String(50), default="Tip", nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    resource_url = Column(String(500), default="", nullable=True)
    upvotes = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    author = relationship("User", back_populates="peer_posts")
    comments = relationship("PeerLearningComment", back_populates="post", cascade="all, delete-orphan")
    upvote_records = relationship("PeerLearningUpvote", back_populates="post", cascade="all, delete-orphan")


class PeerLearningUpvote(Base):
    __tablename__ = "peer_learning_upvotes"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_post_user_upvote"),)

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("peer_learning_posts.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    post = relationship("PeerLearningPost", back_populates="upvote_records")


class PeerLearningComment(Base):
    __tablename__ = "peer_learning_comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("peer_learning_posts.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    post = relationship("PeerLearningPost", back_populates="comments")
    author = relationship("User", back_populates="peer_comments")

import json
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.models import (
    LearningRoadmap,
    RoadmapTask,
    Resource,
    CareerGoal,
    ActivityLog
)

ROADMAP_TEMPLATES = {
    "Java Developer": [
        {"phase": "Phase 1: Core Java & OOP", "title": "Master Java Fundamentals & OOP", "description": "Deep dive into JVM memory model, OOP principles, Exception Handling, and Collections Framework.", "priority": "High", "duration_weeks": 2, "skill_tag": "Core Java"},
        {"phase": "Phase 2: Database & CS Core", "title": "DBMS, SQL Queries & JDBC", "description": "Normalization, SQL joins, ACID transactions, and JDBC connection pooling with PostgreSQL.", "priority": "High", "duration_weeks": 2, "skill_tag": "SQL"},
        {"phase": "Phase 3: Frameworks & APIs", "title": "Build Microservices with Spring Boot", "description": "Develop RESTful APIs, Spring Data JPA, JWT security, and automated tests with JUnit.", "priority": "High", "duration_weeks": 3, "skill_tag": "Spring Boot"},
        {"phase": "Phase 4: Placement & Interview Prep", "title": "DSA & Mock Java Technical Interviews", "description": "Practice Striver A2Z DSA sheets, Java concurrency questions, and OS basics.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Python Developer": [
        {"phase": "Phase 1: Python Core", "title": "Advanced Python & OOP Foundations", "description": "Generators, decorators, context managers, async IO, and clean modular architecture.", "priority": "High", "duration_weeks": 2, "skill_tag": "Python"},
        {"phase": "Phase 2: Modern Web Backend", "title": "High-Performance APIs with FastAPI", "description": "Build asynchronous REST endpoints, Pydantic schemas, SQLAlchemy ORM, and JWT auth.", "priority": "High", "duration_weeks": 3, "skill_tag": "FastAPI"},
        {"phase": "Phase 3: Database & CS Core", "title": "SQL Schema Design & OS Fundamentals", "description": "Design relational models, optimize indexing, and understand processes/threads for concurrency.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Operating Systems"},
        {"phase": "Phase 4: Placement & Interview Prep", "title": "DSA & System Design Practice", "description": "Solve coding interview patterns and ship a tested production API portfolio repo.", "priority": "High", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Full Stack Developer": [
        {"phase": "Phase 1: Modern JavaScript Core", "title": "JavaScript ES6+, Async & DOM Mastery", "description": "Execution context, closures, promises, async/await, and browser networking fundamentals.", "priority": "High", "duration_weeks": 2, "skill_tag": "JavaScript"},
        {"phase": "Phase 2: Frontend Engineering", "title": "Modern React & Responsive UI", "description": "Component architecture, Hooks, routing, state patterns, and accessible Tailwind CSS layouts.", "priority": "High", "duration_weeks": 3, "skill_tag": "React.js"},
        {"phase": "Phase 3: Backend & Databases", "title": "REST APIs & Relational Databases", "description": "Server middleware, JWT authentication, SQL queries, and schema normalization.", "priority": "High", "duration_weeks": 3, "skill_tag": "DBMS"},
        {"phase": "Phase 4: Deploy & Interview Prep", "title": "Full-Stack Capstone & DSA Prep", "description": "Deploy frontend on Vercel + backend on Render and practice technical interview rounds.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Frontend Developer": [
        {"phase": "Phase 1: Web & JS Core", "title": "Semantic HTML, CSS & Deep JavaScript", "description": "Flexbox/Grid, accessibility, event loop, closures, and async fetch workflows.", "priority": "High", "duration_weeks": 2, "skill_tag": "JavaScript"},
        {"phase": "Phase 2: React Ecosystem", "title": "React.js Hooks, Forms & State", "description": "Build reusable components, custom hooks, optimistic updates, and SPA navigation.", "priority": "High", "duration_weeks": 3, "skill_tag": "React.js"},
        {"phase": "Phase 3: APIs & Tooling", "title": "REST Integration & Git Workflows", "description": "Axios interceptors, error states, responsive polish, and clean pull requests.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Computer Networks"},
        {"phase": "Phase 4: Portfolio & Prep", "title": "Ship Interactive UI Projects & DSA", "description": "Build 2 polished frontend apps and practice JS/React interview questions.", "priority": "High", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Backend Developer": [
        {"phase": "Phase 1: Language & Core CS", "title": "Python/Java Core & Operating Systems", "description": "Memory, threads, processes, deadlocks, and concurrency primitives for servers.", "priority": "High", "duration_weeks": 2, "skill_tag": "Operating Systems"},
        {"phase": "Phase 2: Networking & APIs", "title": "Computer Networks & REST API Design", "description": "HTTP/HTTPS, TCP/IP, DNS, caching headers, rate limiting, and FastAPI/Spring Boot.", "priority": "High", "duration_weeks": 2, "skill_tag": "Computer Networks"},
        {"phase": "Phase 3: Databases at Scale", "title": "DBMS, SQL Indexing & Transactions", "description": "ACID guarantees, query plans, relational modeling, and migrations.", "priority": "High", "duration_weeks": 3, "skill_tag": "DBMS"},
        {"phase": "Phase 4: Production & Interviews", "title": "System Design & DSA Drills", "description": "Horizontal scaling, queues, load balancers, and coding interview prep.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Data Analyst": [
        {"phase": "Phase 1: SQL & Databases", "title": "SQL Aggregations, Joins & Window Functions", "description": "Master SELECT, GROUP BY, HAVING, CTEs, and relational analytics schemas.", "priority": "High", "duration_weeks": 2, "skill_tag": "DBMS"},
        {"phase": "Phase 2: Python for Analysis", "title": "Python Fundamentals & Scripting", "description": "Functions, file I/O, data cleaning scripts, and notebooks.", "priority": "High", "duration_weeks": 2, "skill_tag": "Python"},
        {"phase": "Phase 3: Insights & Storytelling", "title": "Exploratory Data Analysis & Visualization", "description": "Turn raw CSV/SQL outputs into crisp executive dashboards and actionable recommendations.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Machine Learning"},
        {"phase": "Phase 4: Placement Prep", "title": "Case Studies & SQL Mock Interviews", "description": "Practice business metric questions, SQL whiteboarding, and portfolio storytelling.", "priority": "High", "duration_weeks": 2, "skill_tag": "Software Engineering"}
    ],
    "Data Scientist": [
        {"phase": "Phase 1: Python & Statistics", "title": "Python Mastery & Probability Foundations", "description": "Clean Python workflows paired with visual stats intuition.", "priority": "High", "duration_weeks": 2, "skill_tag": "Python"},
        {"phase": "Phase 2: Data Engineering Basics", "title": "SQL, DBMS & Feature Pipelines", "description": "Extract clean modeling datasets directly from relational databases.", "priority": "High", "duration_weeks": 2, "skill_tag": "DBMS"},
        {"phase": "Phase 3: Machine Learning Core", "title": "Supervised & Unsupervised ML Models", "description": "Regression, classification, trees, boosting, cross-validation, and Scikit-Learn.", "priority": "High", "duration_weeks": 3, "skill_tag": "Machine Learning"},
        {"phase": "Phase 4: Applied Projects", "title": "End-to-End ML Deployment & Interviews", "description": "Serve trained models with FastAPI and explain bias-variance tradeoffs clearly.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Scikit-Learn"}
    ],
    "AI/ML Engineer": [
        {"phase": "Phase 1: Python & Math Intuition", "title": "Python Engineering & Statistics", "description": "Idiomatic Python, NumPy/Pandas vectors, and statistical intuition.", "priority": "High", "duration_weeks": 2, "skill_tag": "Python"},
        {"phase": "Phase 2: Core Machine Learning", "title": "Algorithms, Feature Engineering & Evaluation", "description": "Train, validate, and tune models cleanly with Scikit-Learn and proper metrics.", "priority": "High", "duration_weeks": 3, "skill_tag": "Machine Learning"},
        {"phase": "Phase 3: Deep Learning & APIs", "title": "Neural Nets & Model Serving APIs", "description": "Wrap models in FastAPI endpoints with safe fallbacks and evaluation harnesses.", "priority": "High", "duration_weeks": 3, "skill_tag": "FastAPI"},
        {"phase": "Phase 4: Placement Prep", "title": "DSA & ML System Design Interviews", "description": "Balance coding interview fluency with practical ML latency and drift tradeoffs.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "Data Structures & Algorithms"}
    ],
    "Software Engineer": [
        {"phase": "Phase 1: DSA & Core Coding", "title": "Data Structures & Algorithms Track", "description": "Arrays, recursion, trees, graphs, greedy, and dynamic programming for placements.", "priority": "High", "duration_weeks": 3, "skill_tag": "Data Structures & Algorithms"},
        {"phase": "Phase 2: Core CS Subjects", "title": "Operating Systems & DBMS Mastery", "description": "Deadlocks, paging, scheduling, normalization, indexing, and transactions.", "priority": "High", "duration_weeks": 2, "skill_tag": "Operating Systems"},
        {"phase": "Phase 3: Networks & Engineering", "title": "Computer Networks & Software Engineering", "description": "TCP/IP, HTTP, SDLC, testing, Git workflows, and clean design.", "priority": "High", "duration_weeks": 2, "skill_tag": "Computer Networks"},
        {"phase": "Phase 4: Projects & Interviews", "title": "OOP, DBMS Revision & Mock Rounds", "description": "Build a deployed capstone project and rehearse structured technical explanations.", "priority": "Medium", "duration_weeks": 2, "skill_tag": "DBMS"}
    ]
}

def generate_roadmap_for_student(
    user_id: int,
    target_role: str,
    db: Session,
    regenerate: bool = False
) -> LearningRoadmap:
    # Keep CareerGoal synchronized
    goal = db.query(CareerGoal).filter(CareerGoal.user_id == user_id).order_by(CareerGoal.created_at.desc()).first()
    if goal:
        goal.target_role = target_role
    else:
        db.add(CareerGoal(user_id=user_id, target_role=target_role, preferred_domain="Technology"))

    existing = db.query(LearningRoadmap).filter(
        LearningRoadmap.user_id == user_id,
        LearningRoadmap.target_role == target_role
    ).first()

    if existing and not regenerate:
        db.commit()
        return existing

    if existing and regenerate:
        db.delete(existing)
        db.flush()

    template = ROADMAP_TEMPLATES.get(target_role, ROADMAP_TEMPLATES["Software Engineer"])

    roadmap = LearningRoadmap(
        user_id=user_id,
        title=f"{target_role} Career Roadmap",
        target_role=target_role
    )
    db.add(roadmap)
    db.flush()

    for item in template:
        # Prioritize YouTube instructor playlists first, then docs/practice
        yt_res = db.query(Resource).filter(
            Resource.is_youtube == True,
            Resource.skill_name.ilike(f"%{item['skill_tag']}%")
        ).limit(2).all()
        other_res = db.query(Resource).filter(
            Resource.is_youtube == False,
            Resource.skill_name.ilike(f"%{item['skill_tag']}%")
        ).limit(1).all()

        combined = yt_res + other_res
        if not combined:
            combined = db.query(Resource).filter(Resource.is_youtube == True).limit(1).all()

        resources_data = [
            {
                "title": r.title,
                "url": r.url,
                "type": r.resource_type,
                "instructor": r.instructor or "",
                "language": r.language or "English",
                "is_youtube": bool(r.is_youtube)
            }
            for r in combined
        ]

        task = RoadmapTask(
            roadmap_id=roadmap.id,
            phase=item["phase"],
            title=item["title"],
            description=item["description"],
            priority=item["priority"],
            duration_weeks=item["duration_weeks"],
            resources_json=json.dumps(resources_data),
            status="Pending"
        )
        db.add(task)

    log = ActivityLog(
        user_id=user_id,
        activity_type="Roadmap",
        description=f"Generated personalized 4-phase learning roadmap for '{target_role}' with YouTube playlists."
    )
    db.add(log)
    db.commit()
    db.refresh(roadmap)
    return roadmap

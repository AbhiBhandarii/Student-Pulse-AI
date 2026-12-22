from typing import List, Dict, Any

PROJECT_CATALOGUE = [
    # --- BEGINNER ---
    {
        "roles": ["Python Developer", "Data Analyst", "Software Engineer"],
        "difficulty_level": "Beginner",
        "primary_language": "Python",
        "title": "Personal Expense & Placement Prep Analytics Tracker",
        "description": "A clean CLI + FastAPI app that logs daily coding hours, expenses, and mock scores with weekly CSV summaries.",
        "problem_statement": "Students often lose track of how consistently they practice DSA or manage monthly hostel/tuition budgets.",
        "why_it_helps": "Teaches CRUD fundamentals, file/CSV parsing, SQL basics, and clean API structuring — perfect as a first GitHub project recruiters actually understand.",
        "technologies": ["Python", "SQLite", "FastAPI", "Pandas", "Recharts"],
        "features": ["Add/edit/delete daily logs", "Category totals & weekly streak summary", "Export clean CSV reports"],
        "skills_developed": ["Python Fundamentals", "SQL Queries", "REST APIs", "Git Workflows"],
        "implementation_steps": ["Design SQL tables for entries & categories", "Build REST endpoints with validation", "Add charts & README screenshots"],
        "expected_outcome": "A clean starter repo proving end-to-end persistence and data summaries."
    },
    {
        "roles": ["Frontend Developer", "Full Stack Developer"],
        "difficulty_level": "Beginner",
        "primary_language": "JavaScript",
        "title": "Smart Study Pomodoro & YouTube Syllabus Tracker",
        "description": "A responsive web dashboard for tracking exam subjects, playlist progress (OS/DBMS/CN), and timed focus sessions.",
        "problem_statement": "Watching 60-video YouTube playlists without tracking watched lectures leads to unfinished prep before mid-sems.",
        "why_it_helps": "Strengthens React state, custom hooks, accessible responsive layouts, and browser storage without overwhelming backend setup.",
        "technologies": ["React.js", "Tailwind CSS", "JavaScript", "LocalStorage"],
        "features": ["Focus timer with break reminders", "Subject checklists with progress bars", "Light/Dark Studio theme"],
        "skills_developed": ["React Hooks", "Responsive UI", "State Management", "UX Polish"],
        "implementation_steps": ["Sketch clean card layout", "Implement timer hook & checklist state", "Deploy live demo to Vercel"],
        "expected_outcome": "A polished, deployed link ready for your resume header."
    },
    {
        "roles": ["Java Developer", "Software Engineer"],
        "difficulty_level": "Beginner",
        "primary_language": "Java",
        "title": "Library Book Borrowing & Fine Calculator (OOP + JDBC)",
        "description": "A console or REST-backed library tracker demonstrating OOP inheritance, custom exceptions, collections, and JDBC.",
        "problem_statement": "Small campus libraries need reliable tracking of due dates, member limits, and overdue fines.",
        "why_it_helps": "Directly proves Core Java, OOP design, Collections Framework, and database connectivity asked in entry-level Java interviews.",
        "technologies": ["Core Java", "OOP Concepts", "Collections", "JDBC", "MySQL / PostgreSQL"],
        "features": ["Issue/return book workflows", "Custom overdue exception handling", "PreparedStatement SQL persistence"],
        "skills_developed": ["OOP Principles", "Exception Handling", "JDBC", "Unit Testing"],
        "implementation_steps": ["Model Book, Member, Loan classes", "Wire JDBC DAO layer with PreparedStatements", "Write JUnit tests for fine logic"],
        "expected_outcome": "An interview-ready Java fundamentals showcase."
    },

    # --- INTERMEDIATE / MEDIUM ---
    {
        "roles": ["Full Stack Developer", "Backend Developer", "Java Developer", "Software Engineer"],
        "difficulty_level": "Intermediate",
        "primary_language": "Python / Java",
        "title": "Campus Placement & Peer Skill-Swap Portal",
        "description": "Multi-department portal connecting students from the same college to track drives, verify MCQs, and swap skills.",
        "problem_statement": "Students across CSE, MCA, and IT often lack a shared place to discover skilled peers or organize study groups.",
        "why_it_helps": "Shows JWT authentication, multi-tenant data isolation by college ID, relational foreign keys, and live interactive dashboards.",
        "technologies": ["React.js", "FastAPI / Spring Boot", "PostgreSQL", "JWT", "Tailwind CSS"],
        "features": ["College API autocomplete & department filters", "Skill-swap matching & connections", "Role-based analytics dashboards"],
        "skills_developed": ["JWT Security", "Relational Schema Design", "Full-Stack Integration", "Deployment"],
        "implementation_steps": ["Design normalized SQL tables", "Add auth + tenant-scoped APIs", "Connect React UI & deploy live"],
        "expected_outcome": "A flagship full-stack SaaS portfolio app with real multi-user value."
    },
    {
        "roles": ["Python Developer", "Data Analyst", "Data Scientist", "AI/ML Engineer"],
        "difficulty_level": "Intermediate",
        "primary_language": "Python",
        "title": "Tech Job Market & Resume Keyword Intelligence Engine",
        "description": "NLP pipeline that analyzes job descriptions to extract trending stacks and score student resumes transparently.",
        "problem_statement": "Freshers struggle to guess which frameworks matter most for entry-level roles in their target domain.",
        "why_it_helps": "Demonstrates practical text processing, Scikit-Learn TF-IDF/metrics, FastAPI endpoints, and visual storytelling with charts.",
        "technologies": ["Python", "FastAPI", "Pandas", "NumPy", "Scikit-Learn", "React.js"],
        "features": ["Skill frequency trend charts", "Resume ATS keyword gap checker", "Role-wise skill comparison"],
        "skills_developed": ["Data Cleaning", "NLP Basics", "API Engineering", "Visualization"],
        "implementation_steps": ["Collect clean job posting dataset", "Extract TF-IDF skill keywords", "Expose FastAPI endpoints & plot insights"],
        "expected_outcome": "Strong proof of applied Python data engineering and ML intuition."
    },
    {
        "roles": ["Frontend Developer", "Full Stack Developer"],
        "difficulty_level": "Intermediate",
        "primary_language": "TypeScript",
        "title": "Browser-Based Algorithm Visualizer & Code Notes Studio",
        "description": "Interactive sandbox animating sorting, BFS/DFS, and Dijkstra step-by-step with speed controls and complexity notes.",
        "problem_statement": "Static textbook diagrams make graph traversals and recursion stacks hard to internalize.",
        "why_it_helps": "Combines deep DSA mastery with impressive frontend animation state control — recruiters love live interactive demos.",
        "technologies": ["React.js", "TypeScript", "Tailwind CSS", "HTML5 Canvas / SVG"],
        "features": ["Step forward/pause/rewind playback", "Custom graph wall drawing", "Side-by-side time complexity badges"],
        "skills_developed": ["Algorithms", "TypeScript", "State Machines", "UI Craft"],
        "implementation_steps": ["Implement generator-based algo steps", "Render smooth grid/node animations", "Host live on Vercel"],
        "expected_outcome": "Dual signal of strong CS fundamentals and modern UI engineering."
    },

    # --- ADVANCED ---
    {
        "roles": ["Java Developer", "Backend Developer", "Software Engineer"],
        "difficulty_level": "Advanced",
        "primary_language": "Java",
        "title": "ACID-Compliant Distributed Wallet & Transaction Ledger",
        "description": "High-concurrency banking microservice featuring idempotent transfers, pessimistic locks, and immutable audit logs.",
        "problem_statement": "Naive balance updates corrupt money under simultaneous API requests or network retries.",
        "why_it_helps": "Separates you immediately from CRUD-only candidates by proving real mastery of ACID isolation, race conditions, and double-entry ledgers.",
        "technologies": ["Core Java", "Spring Boot", "PostgreSQL", "Redis", "Docker", "JUnit"],
        "features": ["SELECT FOR UPDATE concurrency safety", "Idempotency keys against double charges", "Immutable debit/credit ledger + load tests"],
        "skills_developed": ["Concurrency", "ACID Isolation", "System Design", "Integration Testing"],
        "implementation_steps": ["Model accounts & immutable ledger entries", "Add row-level locks & idempotency keys", "Simulate 50 concurrent transfers in tests"],
        "expected_outcome": "Top-tier backend engineering portfolio piece for product-company SDE rounds."
    },
    {
        "roles": ["AI/ML Engineer", "Data Scientist", "Python Developer"],
        "difficulty_level": "Advanced",
        "primary_language": "Python",
        "title": "Evaluation-First RAG Study Assistant for Course PDFs",
        "description": "Document Q&A service indexing syllabus PDFs with citations, hallucination checks, and offline retrieval fallback.",
        "problem_statement": "Generic chatbots fabricate exam answers without referencing the student's actual lecture notes.",
        "why_it_helps": "Proves modern AI engineering discipline: chunking, embeddings, grounded citations, latency tracking, and automated evaluation suites.",
        "technologies": ["Python", "FastAPI", "PostgreSQL (pgvector)", "Scikit-Learn / Embeddings", "React.js"],
        "features": ["PDF upload & chunk indexing", "Grounded page-number citations", "Accuracy evaluation harness on test Q&A"],
        "skills_developed": ["RAG Architecture", "Vector Search", "Prompt Safety", "AI Evaluation"],
        "implementation_steps": ["Parse PDFs into overlapping chunks", "Implement hybrid keyword + vector retrieval", "Measure citation recall & add fallback"],
        "expected_outcome": "Production-minded AI/ML project beyond simple API wrapper demos."
    },
    {
        "roles": ["Full Stack Developer", "Backend Developer", "Software Engineer"],
        "difficulty_level": "Advanced",
        "primary_language": "TypeScript / Python",
        "title": "Real-Time Collaborative Whiteboard & Interview Room",
        "description": "Low-latency room supporting synchronized drawing, shared code pad, WebSockets, and session replay.",
        "problem_statement": "Remote peer mock interviews and study groups need shared visual thinking without heavy video apps.",
        "why_it_helps": "Demonstrates WebSockets, conflict resolution, scalable room state, authentication, and sharp full-stack system design.",
        "technologies": ["React.js", "WebSockets", "FastAPI / Node.js", "Redis", "Docker"],
        "features": ["Multi-user cursors & live canvas sync", "Room snapshots persisted to DB", "Integrated interview timer & notes"],
        "skills_developed": ["WebSockets", "Distributed State", "Performance Tuning", "Security"],
        "implementation_steps": ["Build WebSocket broadcast gateway", "Throttle canvas event streams", "Persist room state snapshots & stress test"],
        "expected_outcome": "Standout advanced engineering showcase for SDE-1 & internship loops."
    },
]

def get_recommended_projects(target_role: str = "", missing_skills: List[str] = None) -> List[Dict[str, Any]]:
    matched = [p for p in PROJECT_CATALOGUE if not target_role or target_role in p["roles"]]
    # Ensure every difficulty tier (Beginner, Intermediate, Advanced) is represented
    present_tiers = {p["difficulty_level"] for p in matched}
    for tier in ["Beginner", "Intermediate", "Advanced"]:
        if tier not in present_tiers:
            extra = next((p for p in PROJECT_CATALOGUE if p["difficulty_level"] == tier and p not in matched), None)
            if extra:
                matched.append(extra)
    order = {"Beginner": 0, "Intermediate": 1, "Advanced": 2}
    matched.sort(key=lambda p: order.get(p["difficulty_level"], 9))
    return matched

import re
import io
from typing import Dict, Any, List

ACTION_VERBS = [
    "built", "developed", "engineered", "designed", "implemented", "optimized",
    "automated", "deployed", "integrated", "led", "created", "reduced", "improved",
    "launched", "architected", "migrated", "tested", "delivered", "analyzed", "scaled"
]

CORE_SECTIONS = {
    "education": ["education", "b.tech", "b.e", "mca", "bca", "university", "college", "cgpa", "gpa", "degree"],
    "skills": ["skills", "technical skills", "technologies", "languages", "frameworks", "tools"],
    "projects": ["projects", "academic projects", "personal projects", "github"],
    "experience": ["experience", "internship", "intern", "work history", "employment"],
    "certifications": ["certifications", "certificates", "awards", "achievements", "honors"],
}

DEFAULT_ROLE_KEYWORDS = {
    "Java Developer": ["java", "oop", "spring boot", "rest", "api", "sql", "postgresql", "mysql", "jdbc", "git", "dsa", "junit", "docker", "microservices"],
    "Python Developer": ["python", "fastapi", "django", "flask", "sql", "postgresql", "rest", "api", "git", "docker", "pytest", "pandas", "oop", "async"],
    "Full Stack Developer": ["react", "javascript", "typescript", "html", "css", "tailwind", "node", "express", "fastapi", "sql", "mongodb", "rest", "git", "jwt"],
    "Frontend Developer": ["react", "javascript", "typescript", "html", "css", "tailwind", "responsive", "accessibility", "vite", "git", "api", "state"],
    "Backend Developer": ["python", "java", "node", "sql", "postgresql", "redis", "rest", "api", "docker", "jwt", "indexing", "acid", "git", "testing"],
    "Data Analyst": ["sql", "python", "pandas", "numpy", "excel", "power bi", "tableau", "statistics", "dashboard", "visualization", "cleaning", "reporting"],
    "Data Scientist": ["python", "sql", "pandas", "numpy", "scikit-learn", "machine learning", "statistics", "regression", "classification", "cross-validation", "nlp"],
    "AI/ML Engineer": ["python", "machine learning", "deep learning", "pytorch", "tensorflow", "scikit-learn", "fastapi", "llm", "nlp", "docker", "evaluation", "api"],
    "Software Engineer": ["data structures", "algorithms", "dsa", "oop", "operating systems", "dbms", "sql", "computer networks", "git", "testing", "system design", "api"],
}

def extract_text_from_upload(filename: str, content_bytes: bytes) -> str:
    lower = (filename or "").lower()
    if lower.endswith(".txt") or lower.endswith(".md") or lower.endswith(".csv"):
        return content_bytes.decode("utf-8", errors="ignore")
    if lower.endswith(".pdf"):
        # Attempt clean PDF text extraction using pypdf if installed, else extract readable ASCII/UTF-8 tokens
        try:
            import pypdf  # type: ignore
            reader = pypdf.PdfReader(io.BytesIO(content_bytes))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            raw = content_bytes.decode("latin-1", errors="ignore")
            chunks = re.findall(r"\(([^()]{3,})\)", raw)
            if chunks:
                return " ".join(chunks)
            return re.sub(r"[^A-Za-z0-9@\.\+\-/:,\s]", " ", raw)
    return content_bytes.decode("utf-8", errors="ignore")

def evaluate_resume_ats(resume_text: str, target_role: str = "Software Engineer", job_description: str = "") -> Dict[str, Any]:
    text = (resume_text or "").strip()
    lower = text.lower()
    words = re.findall(r"[a-zA-Z0-9\+#\.]+", text)
    word_count = len(words)

    suggestions: List[str] = []
    score = 0.0

    # 1. Contact Signals (15 pts)
    has_email = bool(re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text))
    has_phone = bool(re.search(r"(\+?\d[\d\-\s]{8,14}\d)", text))
    has_link = any(tok in lower for tok in ["github.com", "linkedin.com", "portfolio", "http://", "https://"])
    contact_pts = (5 if has_email else 0) + (5 if has_phone else 0) + (5 if has_link else 0)
    score += contact_pts
    if not has_email:
        suggestions.append("Add a professional email address near the top of your resume.")
    if not has_phone:
        suggestions.append("Include a reachable phone number.")
    if not has_link:
        suggestions.append("Include your GitHub profile and LinkedIn URL so recruiters can verify your code.")

    # 2. Section Completeness (25 pts)
    section_status = {}
    present_sections = 0
    for sec, cues in CORE_SECTIONS.items():
        found = any(c in lower for c in cues)
        section_status[sec] = found
        if found:
            present_sections += 1
        else:
            suggestions.append(f"Add a clear '{sec.title()}' section heading for ATS parsers.")
    score += (present_sections / len(CORE_SECTIONS)) * 25.0

    # 3. Keyword Match (35 pts)
    target_keywords: List[str] = []
    if job_description and len(job_description.strip()) > 20:
        jd_lower = job_description.lower()
        all_known = set(kw for kws in DEFAULT_ROLE_KEYWORDS.values() for kw in kws)
        target_keywords = [kw for kw in sorted(all_known) if kw in jd_lower]
    if not target_keywords:
        target_keywords = DEFAULT_ROLE_KEYWORDS.get(target_role, DEFAULT_ROLE_KEYWORDS["Software Engineer"])

    matched_keywords = [kw for kw in target_keywords if kw in lower]
    missing_keywords = [kw for kw in target_keywords if kw not in lower]
    kw_ratio = len(matched_keywords) / len(target_keywords) if target_keywords else 0.5
    score += kw_ratio * 35.0
    if missing_keywords:
        suggestions.append(
            f"Weave relevant missing keywords naturally into your Projects/Skills: {', '.join(missing_keywords[:6])}."
        )

    # 4. Action Verbs & Quantifiable Metrics (15 pts)
    verbs_used = [v for v in ACTION_VERBS if re.search(rf"\b{v}\b", lower)]
    metrics_found = re.findall(r"\b\d+(?:\.\d+)?%|\b\d+\+?\s*(?:users|requests|ms|apis|projects|students|tests|queries|x)\b", lower)
    verb_pts = min(8.0, len(verbs_used) * 1.6)
    metric_pts = min(7.0, len(metrics_found) * 2.5)
    score += verb_pts + metric_pts
    if len(verbs_used) < 3:
        suggestions.append("Start bullet points with strong action verbs (e.g., Built, Engineered, Optimized, Deployed, Automated).")
    if len(metrics_found) < 2:
        suggestions.append("Quantify impact with numbers (e.g., 'Reduced API latency by 35%', 'Passed 17 automated tests', 'Served 100+ students').")

    # 5. Length & Readability (10 pts)
    if 180 <= word_count <= 850:
        score += 10.0
    elif 90 <= word_count < 180:
        score += 5.0
        suggestions.append("Your resume appears brief — expand project bullets with architecture, tech stack, and outcomes.")
    elif word_count > 850:
        score += 6.0
        suggestions.append("Consider tightening content to fit cleanly within 1–2 concise pages for student/entry-level roles.")
    else:
        suggestions.append("Paste or upload your full resume text for an accurate ATS score.")

    final_score = round(min(100.0, score), 1)
    band = (
        "ATS Ready" if final_score >= 80
        else "Good — Needs Polish" if final_score >= 60
        else "Needs Improvement"
    )

    return {
        "ats_score": final_score,
        "band": band,
        "word_count": word_count,
        "target_role": target_role,
        "contact_checks": {
            "email": has_email,
            "phone": has_phone,
            "links": has_link,
        },
        "section_checks": section_status,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "action_verbs_found": verbs_used,
        "quantified_metrics_count": len(metrics_found),
        "suggestions": suggestions[:8],
    }

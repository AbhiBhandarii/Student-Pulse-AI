import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.models import (
    InterviewSession,
    InterviewResponse,
    ActivityLog
)
from app.services.ai_service import ai_service

EXPERIENCE_LEVELS = [
    "0 (Student / Fresher)",
    "0-1 yrs (Intern / New Grad)",
    "1-3 yrs (Junior / SDE-1)",
    "3-5 yrs (Mid-Level)",
    "5+ yrs (Senior)"
]

STARTER_QUESTIONS: Dict[str, List[Dict[str, Any]]] = {
    "Java Developer": [
        {"id": 101, "category": "Technical Interview", "experience": "0 (Student / Fresher)", "question": "Explain how OOP encapsulation and polymorphism help keep a growing Java codebase maintainable.", "hint": "Mention access modifiers, interfaces, runtime dispatch, and swapping implementations safely.", "model_answer": "Encapsulation hides internal state behind validated methods, preventing unintended coupling. Polymorphism lets callers depend on interfaces rather than concrete classes, so new implementations can be plugged in without rewriting client code."},
        {"id": 102, "category": "Technical Interview", "experience": "1-3 yrs (Junior / SDE-1)", "question": "Explain the internal working of HashMap in Java. What happens during a hash collision?", "hint": "Mention buckets, hashCode(), equals(), linked list, and Red-Black tree (Java 8+ TREEIFY_THRESHOLD = 8).", "model_answer": "HashMap stores Node entries inside bucket arrays indexed via hashCode(). On collisions, nodes chain in a linked list; once a bucket exceeds 8 items (with table capacity >= 64), Java 8 converts it to a Red-Black tree, turning worst-case lookup from O(N) to O(log N)."},
        {"id": 103, "category": "Database", "experience": "3-5 yrs (Mid-Level)", "question": "How does Spring Boot's @Transactional proxy handle rollback, self-invocation pitfalls, and propagation?", "hint": "AOP proxy interception, RuntimeException vs checked exceptions, REQUIRES_NEW vs REQUIRED.", "model_answer": "Spring wraps beans in AOP proxies. External calls enter the proxy which opens/binds a connection via ThreadLocal. Self-invocation bypasses the proxy so @Transactional won't fire. By default only unchecked exceptions trigger rollback."},
    ],
    "Python Developer": [
        {"id": 201, "category": "Programming", "experience": "0 (Student / Fresher)", "question": "What is the difference between a list, tuple, set, and dictionary in Python, and when do you pick each?", "hint": "Mutability, ordering, hashability, O(1) average lookup.", "model_answer": "Lists are mutable ordered sequences; tuples are immutable sequences safe as dict keys; sets store unique hashable items for O(1) membership checks; dicts map unique keys to values with O(1) average lookup."},
        {"id": 202, "category": "Technical Interview", "experience": "1-3 yrs (Junior / SDE-1)", "question": "How does FastAPI achieve high concurrency with 'async def' vs standard 'def' routes, and how does the GIL factor in?", "hint": "Event loop vs thread pool, I/O-bound vs CPU-bound work.", "model_answer": "'async def' executes directly on the asyncio event loop for non-blocking I/O. Standard 'def' runs inside a threadpool so blocking calls don't freeze the loop. For CPU-heavy tasks constrained by the GIL, use multiprocessing or worker queues."},
    ],
    "Full Stack Developer": [
        {"id": 301, "category": "Technical Interview", "experience": "0 (Student / Fresher)", "question": "Walk me through what happens from the moment a user clicks 'Login' in React until the dashboard renders.", "hint": "Form submit, Axios POST, HTTPS/CORS, bcrypt check, JWT issue, Authorization header, protected GET.", "model_answer": "React sends credentials over HTTPS via Axios. FastAPI validates CORS & Pydantic schema, verifies the bcrypt hash, returns a signed JWT. React stores the token, attaches Authorization: Bearer headers to subsequent API calls, and renders protected dashboard state."},
        {"id": 302, "category": "Technical Interview", "experience": "1-3 yrs (Junior / SDE-1)", "question": "What is React's Virtual DOM reconciliation and why do unstable array index keys break stateful lists?", "hint": "Diffing heuristics, component identity, preserving input focus/state on reorder.", "model_answer": "React diffs the virtual tree against the prior snapshot and batches minimal real DOM edits. Using array indices as keys ties state to position instead of item identity, causing stale inputs or misordered animations when items are inserted or deleted."},
    ],
    "Backend Developer": [
        {"id": 501, "category": "Database", "experience": "0-1 yrs (Intern / New Grad)", "question": "Explain ACID properties in DBMS and give a concrete example of why Atomicity and Isolation matter together.", "hint": "Bank transfer debit + credit, concurrent reads, dirty/non-repeatable reads.", "model_answer": "Atomicity ensures debit and credit both succeed or both roll back. Isolation keeps concurrent transfers from observing half-updated balances or overwriting each other."},
        {"id": 502, "category": "Technical Interview", "experience": "1-3 yrs (Junior / SDE-1)", "question": "What happens internally when you add a B-Tree index to a SQL column, and what tradeoff does it introduce?", "hint": "Sorted lookups O(log N), disk space, slower writes.", "model_answer": "A B-Tree index stores sorted key pointers, turning full scans into O(log N) seeks. The tradeoff is extra disk/RAM usage and extra update work on every INSERT/UPDATE/DELETE."},
    ],
    "Software Engineer": [
        {"id": 901, "category": "DSA", "experience": "0 (Student / Fresher)", "question": "When would you choose a Hash Table, a Heap, or a Balanced BST to solve a coding problem?", "hint": "O(1) lookup vs dynamic min/max vs sorted range queries.", "model_answer": "Choose a Hash Table for O(1) key lookups, a Heap for dynamic Top-K or min/max extraction, and a Balanced BST for ordered traversal and range queries."},
        {"id": 902, "category": "Technical Interview", "experience": "1-3 yrs (Junior / SDE-1)", "question": "Explain Coffman's four necessary conditions for deadlock in Operating Systems and a practical prevention strategy.", "hint": "Mutual exclusion, hold and wait, no preemption, circular wait.", "model_answer": "Deadlock requires mutual exclusion, hold-and-wait, no preemption, and circular wait simultaneously. Imposing a strict global lock acquisition order breaks circular wait in real systems."},
    ],
}

FILLER_WORDS = ["um", "uh", "like", "actually", "basically", "literally", "you know", "sort of", "kind of", "maybe i think", "stuff", "things"]

def get_interview_questions(target_role: str, category: str = "Technical Interview", difficulty: str = "0 (Student / Fresher)") -> List[Dict[str, Any]]:
    role_qs = list(STARTER_QUESTIONS.get(target_role, STARTER_QUESTIONS["Software Engineer"]))
    # Prefer matching experience level first, otherwise return all role questions
    matched = [q for q in role_qs if q["experience"].lower() == difficulty.lower()]
    if not matched:
        matched = role_qs
    return [
        {
            "id": q["id"],
            "category": q.get("category", category),
            "difficulty": q.get("experience", difficulty),
            "question": q["question"],
            "hint": q["hint"],
            "model_answer": q["model_answer"],
        }
        for q in matched
    ]

def generate_dynamic_followup(
    target_role: str,
    experience: str,
    prev_question: str,
    student_answer: str,
    turn_number: int = 2
) -> Dict[str, Any]:
    """Generates a tailored follow-up interview question based on the student's actual previous answer."""
    ans_lower = (student_answer or "").lower()
    exp_is_senior = any(x in (experience or "") for x in ["3-5", "5+"])

    if any(k in ans_lower for k in ["index", "b-tree", "database", "sql", "transaction"]):
        q = (
            "You mentioned databases — how would you handle a sudden 10x read spike and prevent deadlocks on hot rows?"
            if exp_is_senior
            else "Follow-up: How do you decide which SQL column deserves an index, and how would you verify the query got faster?"
        )
        hint = "Mention EXPLAIN ANALYZE, cardinality, read replicas, caching, or lock ordering."
    elif any(k in ans_lower for k in ["hash", "map", "complexity", "o(1)", "o(log", "tree"]):
        q = "Follow-up: What edge case could push that data structure away from its average time complexity, and how would you mitigate it?"
        hint = "Talk about hash collisions, skewed keys, tree rebalancing, or worst-case O(N)."
    elif any(k in ans_lower for k in ["jwt", "auth", "token", "bcrypt", "password", "cookie"]):
        q = "Follow-up: If a user's laptop is stolen with a valid JWT token still active, how do you revoke access cleanly?"
        hint = "Discuss short-lived access tokens, refresh token rotation, denylist in Redis, or HttpOnly Secure cookies."
    elif any(k in ans_lower for k in ["react", "hook", "dom", "state", "effect"]):
        q = "Follow-up: What causes an infinite re-render loop inside useEffect, and how would you debug and prevent it?"
        hint = "Dependency arrays, unstable object/function references, state updates inside effect without guard."
    elif any(k in ans_lower for k in ["thread", "process", "lock", "deadlock", "async", "gil"]):
        q = "Follow-up: Compare handling 1,000 simultaneous I/O requests with OS threads versus an async event loop."
        hint = "Memory per stack, context switching cost, blocking calls stalling event loop."
    elif len(student_answer.strip().split()) < 15:
        q = f"Can you walk through a concrete real-world example of '{prev_question[:70]}' as if explaining it to a junior teammate?"
        hint = "Use a real scenario, name components clearly, and explain why it matters."
    else:
        q = (
            f"As a {experience} {target_role}, what tradeoff or failure mode would you monitor in production for your approach?"
            if exp_is_senior
            else f"Follow-up #{turn_number}: If this solution had to serve 10,000 students at your college concurrently, what bottleneck appears first?"
        )
        hint = "Think about CPU, memory, database connection pools, caching, timeouts, and observability."

    return {
        "id": 2000 + turn_number,
        "category": "Dynamic Follow-Up",
        "difficulty": experience,
        "question": q,
        "hint": hint,
        "model_answer": f"A strong {experience} answer explicitly links your previous point to concrete failure modes, measurable metrics, and pragmatic tradeoffs.",
    }

def analyze_session_communication(answers: List[Dict[str, str]], experience: str = "0 (Student / Fresher)") -> Dict[str, Any]:
    """Audits grammar, filler words, clarity, sentence structure, and confidence across an interview session."""
    if not answers:
        return {
            "clarity_score": 0,
            "grammar_score": 0,
            "overall_score": 0,
            "total_words": 0,
            "filler_words_detected": [],
            "grammar_notes": ["Submit at least one answer to generate communication feedback."],
            "improvement_tips": ["Aim for 40–90 words per technical answer using Structure: Concept → Example → Tradeoff."],
        }

    combined = " ".join((a.get("student_answer") or "").strip() for a in answers)
    lower = combined.lower()
    words = re.findall(r"[a-zA-Z']+", combined)
    total_words = len(words)
    sentences = [s.strip() for s in re.split(r"[.!?]+", combined) if s.strip()]
    avg_sentence_len = round(total_words / len(sentences), 1) if sentences else total_words

    fillers_found = []
    for fw in FILLER_WORDS:
        count = len(re.findall(rf"\b{re.escape(fw)}\b", lower))
        if count > 0:
            fillers_found.append({"word": fw, "count": count})

    grammar_notes = []
    grammar_score = 92.0
    # Lowercase "i" pronoun check
    lowercase_i = len(re.findall(r"(?<![a-zA-Z])i(?![a-zA-Z])", combined))
    if lowercase_i > 0:
        grammar_score -= min(12, lowercase_i * 4)
        grammar_notes.append(f"Capitalize the pronoun 'I' ({lowercase_i} occurrence{'s' if lowercase_i > 1 else ''} detected).")

    # Lowercase sentence start check
    bad_starts = sum(1 for s in sentences if s and s[0].islower())
    if bad_starts > 0:
        grammar_score -= min(12, bad_starts * 3)
        grammar_notes.append(f"Start every sentence with a capital letter ({bad_starts} sentence{'s' if bad_starts > 1 else ''}).")

    # Repeated consecutive words (e.g. "the the")
    dups = re.findall(r"\b(\w+)\s+\1\b", lower)
    if dups:
        grammar_score -= min(10, len(dups) * 4)
        grammar_notes.append(f"Avoid repeated consecutive words: {', '.join(set(dups))}.")

    # Run-on or fragmented sentences
    if avg_sentence_len > 32:
        grammar_score -= 10
        grammar_notes.append(f"Average sentence length is {avg_sentence_len} words — break long thoughts into crisp shorter sentences.")
    elif total_words < 25:
        grammar_score -= 18
        grammar_notes.append("Responses are quite short. Expand with concrete mechanisms and examples.")

    if fillers_found:
        grammar_score -= min(15, sum(f["count"] for f in fillers_found) * 3)

    grammar_score = round(max(30.0, min(100.0, grammar_score)), 1)

    clarity_score = 55.0
    if total_words >= 35 * len(answers):
        clarity_score += 20
    elif total_words >= 15 * len(answers):
        clarity_score += 10
    if any(k in lower for k in ["example", "for instance", "because", "therefore", "tradeoff", "advantage", "disadvantage"]):
        clarity_score += 15
    if 1 <= avg_sentence_len <= 25:
        clarity_score += 10
    clarity_score = round(min(100.0, clarity_score), 1)

    tips = []
    if fillers_found:
        tips.append(f"Reduce filler phrasing ({', '.join(f['word'] for f in fillers_found[:3])}) — pause silently for 1 second instead.")
    if not any(k in lower for k in ["example", "for instance", "such as"]):
        tips.append("Include a concrete real-world or project example in every technical answer.")
    if not any(k in lower for k in ["tradeoff", "however", "drawback", "edge case", "complexity"]):
        tips.append(f"For {experience} interviews, always close by mentioning one tradeoff, edge case, or Big-O cost.")
    tips.append("Use the CET structure: Concept (1 line) → Example (1–2 lines) → Tradeoff (1 line).")

    return {
        "clarity_score": clarity_score,
        "grammar_score": grammar_score,
        "overall_score": round((clarity_score + grammar_score) / 2, 1),
        "total_words": total_words,
        "avg_sentence_length": avg_sentence_len,
        "filler_words_detected": fillers_found,
        "grammar_notes": grammar_notes or ["Clean capitalization, punctuation, and sentence flow!"],
        "improvement_tips": tips[:5],
    }

async def evaluate_answer(
    user_id: int,
    target_role: str,
    category: str,
    difficulty: str,
    question: str,
    student_answer: str,
    db: Session,
    session_id: Optional[int] = None
) -> Dict[str, Any]:
    if not session_id:
        session = InterviewSession(
            user_id=user_id,
            category=category,
            target_role=target_role,
            difficulty=difficulty
        )
        db.add(session)
        db.flush()
        session_id = session.id

    result = await ai_service.evaluate_interview_answer(
        role=target_role,
        category=category,
        question=question,
        student_answer=student_answer,
        difficulty=difficulty
    )

    response_record = InterviewResponse(
        session_id=session_id,
        question=question,
        student_answer=student_answer,
        feedback=result.get("feedback", ""),
        score=result.get("score", 70.0),
        strengths=result.get("strengths", ""),
        missing_concepts=result.get("missing_concepts", ""),
        improved_answer=result.get("improved_answer", "")
    )
    db.add(response_record)
    db.add(ActivityLog(
        user_id=user_id,
        activity_type="Interview",
        description=f"Completed interview answer ({difficulty}) with score {result.get('score', 70)}/100."
    ))
    db.commit()

    followup = generate_dynamic_followup(
        target_role=target_role,
        experience=difficulty,
        prev_question=question,
        student_answer=student_answer,
        turn_number=db.query(InterviewResponse).filter(InterviewResponse.session_id == session_id).count() + 1
    )

    result["session_id"] = session_id
    result["next_question"] = followup
    return result

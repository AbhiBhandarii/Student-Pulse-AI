def test_forgot_and_reset_password_flow(client):
    reg = client.post("/api/auth/register", json={
        "name": "Reset Student",
        "email": "reset.test@kiet.edu",
        "password": "OldPassword1!",
        "college": "KIET Group of Institutions, Ghaziabad",
        "college_id": "kiet.edu",
        "department": "CSE"
    })
    assert reg.status_code == 201

    # Duplicate returns clear 409 Conflict
    dup = client.post("/api/auth/register", json={
        "name": "Reset Student",
        "email": "reset.test@kiet.edu",
        "password": "OldPassword1!"
    })
    assert dup.status_code == 409
    assert "already exists" in dup.json()["detail"].lower()

    # Forgot password returns token
    fp = client.post("/api/auth/forgot-password", json={"email": "reset.test@kiet.edu"})
    assert fp.status_code == 200
    token = fp.json()["reset_token"]
    assert token

    # Reset password succeeds
    rp = client.post("/api/auth/reset-password", json={"token": token, "new_password": "NewPassword9!"})
    assert rp.status_code == 200

    # Login with new password succeeds, old fails
    assert client.post("/api/auth/login", json={"email": "reset.test@kiet.edu", "password": "OldPassword1!"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "reset.test@kiet.edu", "password": "NewPassword9!"}).status_code == 200

def test_50_question_randomized_assessment_and_certificate(client, auth_headers):
    q1 = client.get("/api/assessments/questions?category=Operating Systems").json()
    q2 = client.get("/api/assessments/questions?category=Operating Systems").json()
    assert len(q1) == 50
    assert len(q2) == 50
    # Randomized order across attempts
    assert [q["id"] for q in q1] != [q["id"] for q in q2]

    # Submit wrong answers -> Better Luck Next Time certificate
    answers = [{"question_id": q["id"], "selected_answer": "WRONG"} for q in q1]
    res = client.post("/api/assessments/submit", headers=auth_headers, json={
        "category": "Operating Systems",
        "answers": answers
    })
    assert res.status_code == 200
    body = res.json()
    assert body["total_questions"] == 50
    assert body["passed"] is False
    assert body["certificate"]["status_label"] == "Better Luck Next Time"
    cert_code = body["certificate"]["cert_code"]

    # Public certificate lookup works
    pub = client.get(f"/api/assessments/certificates/{cert_code}")
    assert pub.status_code == 200
    assert pub.json()["cert_code"] == cert_code

def test_hard_mastery_check_and_roadmap_sh(client, auth_headers):
    start = client.post("/api/analysis/mastery-check/start", headers=auth_headers, json={"skill_name": "Operating Systems"})
    assert start.status_code == 200
    qs = start.json()["questions"]
    assert len(qs) == 10
    assert start.json()["difficulty"] == "Hard"

    tree = client.get("/api/roadmap/tree?skill=Operating Systems", headers=auth_headers)
    assert tree.status_code == 200
    assert len(tree.json()["nodes"]) >= 5
    first_node = tree.json()["nodes"][0]["id"]

    upd = client.put("/api/roadmap/tree/node", headers=auth_headers, json={
        "skill_key": "Operating Systems",
        "node_id": first_node,
        "status": "Done"
    })
    assert upd.status_code == 200
    assert upd.json()["completed_nodes"] >= 1

def test_ats_checker_and_interview_followup(client, auth_headers):
    resume_text = """
    Alex Developer
    alex@kiet.edu | +91 9876543210 | https://github.com/alex
    Education: B.Tech CSE, KIET, CGPA 8.7
    Skills: Java, Spring Boot, SQL, PostgreSQL, REST API, Docker, Git
    Projects: Built banking ledger microservice and automated 20+ unit tests reducing latency by 35%.
    Experience: Software Intern at Acme Corp
    Certifications: AWS Cloud Practitioner
    """
    ats = client.post("/api/resume/ats-check", headers=auth_headers, json={
        "resume_text": resume_text,
        "target_role": "Java Developer"
    })
    assert ats.status_code == 200
    assert ats.json()["ats_score"] >= 65

    # Interview dynamic follow-up & communication report
    ev = client.post("/api/interview/evaluate", headers=auth_headers, json={
        "target_role": "Java Developer",
        "category": "Technical Interview",
        "difficulty": "0-1 yrs (Intern / New Grad)",
        "question": "Explain HashMap",
        "student_answer": "i um basically think HashMap uses hashCode and buckets for O(1) lookup and handles collisions with trees."
    })
    assert ev.status_code == 200
    assert "next_question" in ev.json()

    rep = client.post("/api/interview/session-report", headers=auth_headers, json={
        "experience": "0-1 yrs (Intern / New Grad)",
        "answers": [{"question": "Explain HashMap", "student_answer": "i um basically think HashMap uses buckets."}]
    })
    assert rep.status_code == 200
    assert len(rep.json()["filler_words_detected"]) >= 1
    assert rep.json()["grammar_score"] < 100

def test_want_to_learn_peer_matching_same_college_dept(client):
    r1 = client.post("/api/auth/register", json={
        "name": "Java Mentor",
        "email": "jmentor@kiet.edu",
        "password": "Password123!",
        "college": "KIET",
        "college_id": "kiet.edu",
        "department": "MCA"
    })
    h1 = {"Authorization": f"Bearer {r1.json()['access_token']}"}
    uid1 = r1.json()["user"]["id"]

    r2 = client.post("/api/auth/register", json={
        "name": "Java Learner",
        "email": "jlearner@kiet.edu",
        "password": "Password123!",
        "college": "KIET",
        "college_id": "kiet.edu",
        "department": "MCA"
    })
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}

    # Mentor has Core Java
    client.post("/api/skills/my-skills", headers=h1, json={
        "skill_name": "Core Java",
        "self_reported_level": "Advanced",
        "is_shareable": True
    })
    # Learner wants to learn Java
    client.post("/api/skills/want-to-learn", headers=h2, json={"skill_name": "Java"})

    want_list = client.get("/api/skills/want-to-learn", headers=h2).json()
    assert len(want_list) == 1
    peers = want_list[0]["matching_peers"]
    assert any(p["user_id"] == uid1 for p in peers)

    # Connect persistently
    conn = client.post(f"/api/peers/{uid1}/connect", headers=h2, json={"skill_context": "Core Java"})
    assert conn.status_code == 201
    pub = client.get(f"/api/peers/{uid1}", headers=h2)
    assert pub.status_code == 200
    assert pub.json()["connection"]["status"] == "Pending"

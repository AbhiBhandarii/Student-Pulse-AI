def test_college_search_and_curated_fallback(client):
    res = client.get("/api/colleges/search?q=KIET")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert any("kiet" in item["college_id"].lower() or "kiet" in item["name"].lower() for item in data)

def test_youtube_resources_for_os_gate_smashers(client):
    res = client.get("/api/resources/youtube?skill=Operating Systems")
    assert res.status_code == 200
    data = res.json()
    assert len(data["playlists"]) >= 1
    assert any("Gate Smashers" in p["instructor"] for p in data["playlists"])
    assert any("PLxCzCOWd7aiGz9donHRrE9I3Mwn6XdP8p" in p["url"] for p in data["playlists"])

def test_same_college_peer_sharing_isolation(client):
    # Register two students at the SAME college (different departments) and one at a DIFFERENT college
    s1 = client.post("/api/auth/register", json={
        "name": "Aarav MCA",
        "email": "aarav.campus@kiet.edu",
        "password": "Password123!",
        "college": "KIET Group of Institutions, Ghaziabad",
        "college_id": "kiet.edu",
        "department": "MCA",
        "degree": "MCA",
        "semester": "Semester 3",
        "career_interest": "Java Developer"
    })
    assert s1.status_code == 201
    h1 = {"Authorization": f"Bearer {s1.json()['access_token']}"}

    s2 = client.post("/api/auth/register", json={
        "name": "Priya CSE",
        "email": "priya.campus@kiet.edu",
        "password": "Password123!",
        "college": "KIET Group of Institutions, Ghaziabad",
        "college_id": "kiet.edu",
        "department": "CSE",
        "degree": "B.Tech CSE",
        "semester": "Semester 5",
        "career_interest": "AI/ML Engineer"
    })
    assert s2.status_code == 201
    h2 = {"Authorization": f"Bearer {s2.json()['access_token']}"}

    s3 = client.post("/api/auth/register", json={
        "name": "Rohan Other",
        "email": "rohan.other@stanford.edu",
        "password": "Password123!",
        "college": "Stanford University",
        "college_id": "stanford.edu",
        "department": "CS",
        "degree": "BS CS",
        "semester": "Semester 4",
        "career_interest": "Software Engineer"
    })
    assert s3.status_code == 201
    h3 = {"Authorization": f"Bearer {s3.json()['access_token']}"}

    # Aarav adds a shareable skill with a learning note
    sk = client.post("/api/skills/my-skills", headers=h1, json={
        "skill_name": "Operating Systems",
        "category": "Computer Science",
        "self_reported_level": "Intermediate",
        "is_shareable": True,
        "learning_note": "Happy to share paging & deadlock notes!"
    })
    assert sk.status_code == 201
    assert sk.json()["is_shareable"] is True

    # Priya (same college kiet.edu) sees Aarav & MCA + CSE departments
    peers_res = client.get("/api/campus/peers", headers=h2)
    assert peers_res.status_code == 200
    peers_data = peers_res.json()
    assert peers_data["college_id"] == "kiet.edu"
    assert peers_data["total_students"] >= 2
    names = [p["name"] for p in peers_data["peers"]]
    assert "Aarav MCA" in names
    assert "Rohan Other" not in names  # Strictly isolated by college_id!

    # Aarav shares a learning post
    post_res = client.post("/api/campus/posts", headers=h1, json={
        "title": "Best OS Playlist for Mid-Sem",
        "content": "Watch Gate Smashers scheduling & deadlock lectures before exams.",
        "skill_tag": "Operating Systems",
        "post_type": "Playlist",
        "resource_url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiGz9donHRrE9I3Mwn6XdP8p"
    })
    assert post_res.status_code == 201
    post_id = post_res.json()["id"]

    # Priya sees the post, upvotes, and comments
    feed_p2 = client.get("/api/campus/posts", headers=h2)
    assert feed_p2.status_code == 200
    assert any(p["id"] == post_id for p in feed_p2.json())

    up_res = client.post(f"/api/campus/posts/{post_id}/upvote", headers=h2)
    assert up_res.status_code == 200
    assert up_res.json()["upvotes"] == 1
    assert up_res.json()["has_upvoted"] is True

    cm_res = client.post(f"/api/campus/posts/{post_id}/comments", headers=h2, json={
        "body": "Thanks! Deadlock lecture saved me."
    })
    assert cm_res.status_code == 201
    assert len(cm_res.json()["comments"]) == 1

    # Rohan (different college) must NOT see kiet.edu posts
    feed_p3 = client.get("/api/campus/posts", headers=h3)
    assert feed_p3.status_code == 200
    assert all(p["id"] != post_id for p in feed_p3.json())

def test_certifications_crud(client, auth_headers):
    res = client.post("/api/profile/certifications", headers=auth_headers, json={
        "title": "AWS Cloud Practitioner",
        "issuing_organization": "Amazon Web Services",
        "completion_date": "2026-08",
        "credential_url": "https://aws.amazon.com/certification/"
    })
    assert res.status_code == 201
    cert_id = res.json()["id"]

    list_res = client.get("/api/profile/certifications", headers=auth_headers)
    assert list_res.status_code == 200
    assert any(c["id"] == cert_id for c in list_res.json())

    del_res = client.delete(f"/api/profile/certifications/{cert_id}", headers=auth_headers)
    assert del_res.status_code == 204

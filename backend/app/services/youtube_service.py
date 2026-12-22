from typing import Dict, Any, List
from urllib.parse import quote_plus
import httpx
from app.core.config import settings

# Curated verified official docs for every common skill
SKILL_DOCS_MAP: Dict[str, Dict[str, str]] = {
    "core java": {"title": "Oracle Java Official Tutorials", "url": "https://docs.oracle.com/javase/tutorial/"},
    "java": {"title": "Oracle Java Official Tutorials", "url": "https://docs.oracle.com/javase/tutorial/"},
    "oop concepts": {"title": "Oracle OOP Concepts Guide", "url": "https://docs.oracle.com/javase/tutorial/java/concepts/"},
    "oop": {"title": "Oracle OOP Concepts Guide", "url": "https://docs.oracle.com/javase/tutorial/java/concepts/"},
    "spring boot": {"title": "Spring Boot Official Guides", "url": "https://spring.io/guides"},
    "jdbc": {"title": "Oracle JDBC Basics Docs", "url": "https://docs.oracle.com/javase/tutorial/jdbc/basics/"},
    "python": {"title": "Python 3 Official Documentation", "url": "https://docs.python.org/3/tutorial/"},
    "fastapi": {"title": "FastAPI Official Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/"},
    "django": {"title": "Django Official Documentation", "url": "https://docs.djangoproject.com/en/stable/intro/"},
    "javascript": {"title": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
    "typescript": {"title": "TypeScript Official Handbook", "url": "https://www.typescriptlang.org/docs/handbook/intro.html"},
    "react.js": {"title": "React Official Docs (react.dev)", "url": "https://react.dev/learn"},
    "react": {"title": "React Official Docs (react.dev)", "url": "https://react.dev/learn"},
    "html/css": {"title": "MDN Learn Web Development", "url": "https://developer.mozilla.org/en-US/docs/Learn"},
    "tailwind css": {"title": "Tailwind CSS Official Docs", "url": "https://tailwindcss.com/docs"},
    "node.js": {"title": "Node.js Official Learn Guide", "url": "https://nodejs.org/en/learn"},
    "express.js": {"title": "Express.js Official Docs", "url": "https://expressjs.com/en/starter/installing.html"},
    "rest apis": {"title": "MDN HTTP & REST Overview", "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview"},
    "sql": {"title": "PostgreSQL Official Docs", "url": "https://www.postgresql.org/docs/current/tutorial.html"},
    "dbms": {"title": "PostgreSQL Relational Docs", "url": "https://www.postgresql.org/docs/current/tutorial-concepts.html"},
    "postgresql": {"title": "PostgreSQL Official Documentation", "url": "https://www.postgresql.org/docs/"},
    "mongodb": {"title": "MongoDB Official Manual", "url": "https://www.mongodb.com/docs/manual/"},
    "redis": {"title": "Redis Official Documentation", "url": "https://redis.io/docs/latest/"},
    "docker": {"title": "Docker Get Started Guide", "url": "https://docs.docker.com/get-started/"},
    "git & github": {"title": "Git Official Pro Book", "url": "https://git-scm.com/book/en/v2"},
    "operating systems": {"title": "GeeksforGeeks OS Reference", "url": "https://www.geeksforgeeks.org/operating-systems/"},
    "computer networks": {"title": "MDN Networking Basics", "url": "https://developer.mozilla.org/en-US/docs/Glossary/TCP"},
    "software engineering": {"title": "Atlassian Agile & SDLC Guide", "url": "https://www.atlassian.com/agile"},
    "data structures & algorithms": {"title": "CP-Algorithms Reference", "url": "https://cp-algorithms.com/"},
    "dsa": {"title": "CP-Algorithms Reference", "url": "https://cp-algorithms.com/"},
    "system design": {"title": "System Design Primer (GitHub)", "url": "https://github.com/donnemartin/system-design-primer"},
    "c++": {"title": "cppreference.com Official Ref", "url": "https://en.cppreference.com/w/"},
    "machine learning": {"title": "Scikit-Learn User Guide", "url": "https://scikit-learn.org/stable/user_guide.html"},
    "deep learning": {"title": "PyTorch Official Tutorials", "url": "https://pytorch.org/tutorials/"},
    "pandas": {"title": "Pandas Official User Guide", "url": "https://pandas.pydata.org/docs/user_guide/index.html"},
    "numpy": {"title": "NumPy Official Docs", "url": "https://numpy.org/doc/stable/user/absolute_beginners.html"},
    "scikit-learn": {"title": "Scikit-Learn User Guide", "url": "https://scikit-learn.org/stable/user_guide.html"},
}

# Verified educator playlists (used when YOUTUBE_API_KEY is not set or API fails)
CURATED_YOUTUBE_PLAYLISTS: Dict[str, List[Dict[str, Any]]] = {
    "operating systems": [
        {
            "title": "Operating System Full Playlist (Complete OS)",
            "instructor": "Gate Smashers",
            "url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiGz9donHRrE9I3Mwn6XdP8p",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Exam & Placement"
        }
    ],
    "computer networks": [
        {
            "title": "Computer Networks Complete Playlist",
            "instructor": "Gate Smashers",
            "url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiGFBD2-2joCpWOLUrDLvVV_",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Exam & Placement"
        }
    ],
    "dbms": [
        {
            "title": "DBMS Full Playlist (Database Management System)",
            "instructor": "Gate Smashers",
            "url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiFAN6I8CuViBuCdJgiOkT2Y",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Placement"
        }
    ],
    "sql": [
        {
            "title": "DBMS & SQL Complete Playlist",
            "instructor": "Gate Smashers",
            "url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiFAN6I8CuViBuCdJgiOkT2Y",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Intermediate"
        }
    ],
    "software engineering": [
        {
            "title": "Software Engineering Full Playlist",
            "instructor": "Gate Smashers",
            "url": "https://www.youtube.com/playlist?list=PLxCzCOWd7aiEed7SKZBnC6ypFDWYLRvB2",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner"
        }
    ],
    "data structures & algorithms": [
        {
            "title": "Striver's A2Z DSA Course Playlist (Placements)",
            "instructor": "Striver (take U forward)",
            "url": "https://www.youtube.com/playlist?list=PLgUwDviBIf0oF6QL8m22w1hIDC1vJ_BHz",
            "language": "English",
            "difficulty": "Beginner → Advanced"
        },
        {
            "title": "DSA Playlist in C++ (Zero to Hero)",
            "instructor": "Coder Army (Rohit Negi)",
            "url": "https://www.youtube.com/playlist?list=PLQEaRBV9gAFu4ovJ41PywklqI7IyXwr01",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Advanced"
        },
        {
            "title": "Algorithms & Complexity Playlist",
            "instructor": "Abdul Bari",
            "url": "https://www.youtube.com/playlist?list=PLDN4rrl48XKpZkf03iYFl-O29szjTrs_O",
            "language": "English",
            "difficulty": "Intermediate"
        }
    ],
    "c++": [
        {
            "title": "DSA Playlist in C++ (Basic to Advanced)",
            "instructor": "Coder Army (Rohit Negi)",
            "url": "https://www.youtube.com/playlist?list=PLQEaRBV9gAFu4ovJ41PywklqI7IyXwr01",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Advanced"
        },
        {
            "title": "Complete C++ DSA Course",
            "instructor": "Apna College",
            "url": "https://www.youtube.com/playlist?list=PLfqMhTWNBTe137I_EPQd34TsgV6IO55pt",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Advanced"
        }
    ],
    "core java": [
        {
            "title": "Complete Java Placement Course",
            "instructor": "Apna College",
            "url": "https://www.youtube.com/playlist?list=PLfqMhTWNBTe3LtFWcvwpqTkUSlB32kJop",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Placement"
        },
        {
            "title": "Java + DSA + Interview Preparation Course",
            "instructor": "Kunal Kushwaha",
            "url": "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ",
            "language": "English",
            "difficulty": "Beginner → Advanced"
        }
    ],
    "oop concepts": [
        {
            "title": "Java OOP + DSA Bootcamp",
            "instructor": "Kunal Kushwaha",
            "url": "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ",
            "language": "English",
            "difficulty": "Beginner → Intermediate"
        }
    ],
    "spring boot": [
        {
            "title": "Spring 6 & Spring Boot Tutorial for Beginners",
            "instructor": "Telusko",
            "url": "https://www.youtube.com/playlist?list=PLsyeobzWxl7qbKoSgR5ub6jolI8-ocxCF",
            "language": "English",
            "difficulty": "Intermediate"
        }
    ],
    "python": [
        {
            "title": "Python Programming Beginner Tutorials",
            "instructor": "Corey Schafer",
            "url": "https://www.youtube.com/playlist?list=PL-osiE80TeTskrapNbzXhwoFUiLCjGgY7",
            "language": "English",
            "difficulty": "Beginner → Intermediate"
        }
    ],
    "javascript": [
        {
            "title": "Chai aur JavaScript Complete Series",
            "instructor": "Chai aur Code (Hitesh Choudhary)",
            "url": "https://www.youtube.com/playlist?list=PLu71SKxNbfoBuX3f4EOACle2y-tRC5Q37",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Advanced"
        }
    ],
    "react.js": [
        {
            "title": "React JS Tutorials Complete Series",
            "instructor": "CodeWithHarry",
            "url": "https://www.youtube.com/playlist?list=PLu0W_9lII9agx66oZnT6IyhcMIbUMNMdt",
            "language": "Hindi / Hinglish",
            "difficulty": "Beginner → Intermediate"
        }
    ],
    "machine learning": [
        {
            "title": "Machine Learning Visual Intuition Playlist",
            "instructor": "StatQuest with Josh Starmer",
            "url": "https://www.youtube.com/playlist?list=PLblh5JKOoLUICTaGLRoHQDuF_7q2GfuJF",
            "language": "English",
            "difficulty": "Beginner → Intermediate"
        }
    ],
}

def get_docs_for_skill(skill_name: str) -> Dict[str, str]:
    key = (skill_name or "").strip().lower()
    if key in SKILL_DOCS_MAP:
        return SKILL_DOCS_MAP[key]
    for k, v in SKILL_DOCS_MAP.items():
        if k in key or key in k:
            return v
    return {
        "title": f"MDN / Docs Search: {skill_name}",
        "url": f"https://devdocs.io/#q={quote_plus(skill_name.strip())}"
    }

def _match_curated_playlists(skill_name: str) -> List[Dict[str, Any]]:
    key = (skill_name or "").strip().lower()
    matches = []
    if key in CURATED_YOUTUBE_PLAYLISTS:
        matches = list(CURATED_YOUTUBE_PLAYLISTS[key])
    else:
        for k, v in CURATED_YOUTUBE_PLAYLISTS.items():
            if k in key or key in k:
                matches.extend(v)
        # Handle common aliases
        if not matches:
            if "dsa" in key or "algorithm" in key or "data structure" in key:
                matches = list(CURATED_YOUTUBE_PLAYLISTS["data structures & algorithms"])
            elif "java" in key and "script" not in key:
                matches = list(CURATED_YOUTUBE_PLAYLISTS["core java"])
            elif "react" in key:
                matches = list(CURATED_YOUTUBE_PLAYLISTS["react.js"])
            elif "os" == key or "operating" in key:
                matches = list(CURATED_YOUTUBE_PLAYLISTS["operating systems"])
            elif "cn" == key or "network" in key:
                matches = list(CURATED_YOUTUBE_PLAYLISTS["computer networks"])

    seen = set()
    unique = []
    for m in matches:
        if m["url"] in seen:
            continue
        seen.add(m["url"])
        unique.append({**m, "is_curated": True, "source": "curated_fallback"})
    return unique[:3]

async def fetch_youtube_playlists(skill_name: str, max_results: int = 3) -> Dict[str, Any]:
    """
    Uses YouTube Data API v3 when YOUTUBE_API_KEY is configured,
    prioritizing popular high-view playlists; otherwise returns curated
    educator playlists (Gate Smashers, CodeWithHarry, Coder Army, Apna College, etc.).
    """
    query_skill = (skill_name or "").strip()
    search_url = f"https://www.youtube.com/results?search_query={quote_plus(query_skill + ' full course playlist')}"
    docs = get_docs_for_skill(query_skill)

    api_key = (settings.YOUTUBE_API_KEY or "").strip()
    if api_key and len(api_key) > 10:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    "https://www.googleapis.com/youtube/v3/search",
                    params={
                        "part": "snippet",
                        "q": f"{query_skill} full course playlist tutorial",
                        "type": "playlist",
                        "order": "viewCount",
                        "maxResults": max_results,
                        "key": api_key,
                    }
                )
                if resp.status_code == 200:
                    items = resp.json().get("items", [])
                    playlists = []
                    for it in items:
                        pid = (it.get("id") or {}).get("playlistId")
                        snip = it.get("snippet") or {}
                        if not pid:
                            continue
                        playlists.append({
                            "title": snip.get("title", f"{query_skill} Playlist"),
                            "instructor": snip.get("channelTitle", "YouTube Educator"),
                            "url": f"https://www.youtube.com/playlist?list={pid}",
                            "language": "English / Hindi",
                            "difficulty": "Curated via YouTube API",
                            "thumbnail": ((snip.get("thumbnails") or {}).get("medium") or {}).get("url", ""),
                            "is_curated": True,
                            "source": "youtube_api",
                        })
                    if playlists:
                        return {
                            "skill": query_skill,
                            "docs": docs,
                            "playlists": playlists,
                            "source": "youtube_api",
                            "youtube_search_url": search_url,
                        }
        except Exception as e:
            print(f"[YouTubeService Warning] API fallback triggered ({type(e).__name__}).")

    curated = _match_curated_playlists(query_skill)
    return {
        "skill": query_skill,
        "docs": docs,
        "playlists": curated,
        "source": "curated_fallback",
        "youtube_search_url": search_url,
    }

def get_embedded_learning_bundle(skill_name: str) -> Dict[str, Any]:
    """Synchronous helper to embed Docs + curated YouTube playlists inside Skill Gap / Dashboard / Roadmap."""
    query_skill = (skill_name or "").strip()
    return {
        "skill": query_skill,
        "docs": get_docs_for_skill(query_skill),
        "playlists": _match_curated_playlists(query_skill),
        "youtube_search_url": f"https://www.youtube.com/results?search_query={quote_plus(query_skill + ' full course playlist')}",
    }

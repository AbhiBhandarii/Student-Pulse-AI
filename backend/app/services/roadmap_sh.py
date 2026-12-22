from typing import Dict, Any, List
from app.services.youtube_service import get_embedded_learning_bundle

ROADMAP_SH_TREES: Dict[str, Dict[str, Any]] = {
    "Operating Systems": {
        "title": "Operating Systems Roadmap",
        "subtitle": "Master OS fundamentals for university exams & product company interviews.",
        "nodes": [
            {"id": "os-1", "step": 1, "level": "Foundation", "title": "OS Basics & Kernel Architecture", "summary": "User mode vs Kernel mode, system calls, monolithic vs microkernel, and booting.", "branches": ["System Calls", "Process Control Block", "Interrupts"], "resource_skill": "Operating Systems"},
            {"id": "os-2", "step": 2, "level": "Core", "title": "Processes & Threads", "summary": "Process states, fork(), context switching, multithreading models, and IPC.", "branches": ["Zombie & Orphan", "Pipes & Shared Memory", "User vs Kernel Threads"], "resource_skill": "Operating Systems"},
            {"id": "os-3", "step": 3, "level": "Core", "title": "CPU Scheduling Algorithms", "summary": "FCFS, SJF, SRTF, Round Robin, Priority Scheduling, Gantt charts, and starvation.", "branches": ["Turnaround Time", "Response Time", "Aging"], "resource_skill": "Operating Systems"},
            {"id": "os-4", "step": 4, "level": "Intermediate", "title": "Synchronization & Deadlocks", "summary": "Critical section, Mutex, Semaphores, Producer-Consumer, Coffman conditions, Banker's Algorithm.", "branches": ["Race Condition", "Deadlock Avoidance", "Dining Philosophers"], "resource_skill": "Operating Systems"},
            {"id": "os-5", "step": 5, "level": "Advanced", "title": "Memory Management & Virtual Memory", "summary": "Paging, segmentation, TLB, demand paging, page replacement (LRU/FIFO/Optimal), thrashing.", "branches": ["Belady's Anomaly", "Page Tables", "Working Set"], "resource_skill": "Operating Systems"},
            {"id": "os-6", "step": 6, "level": "Mastery", "title": "File Systems & Disk Scheduling", "summary": "Inodes, directory structures, FCFS/SSTF/SCAN/C-SCAN disk scheduling, RAID basics.", "branches": ["Seek Time", "Journaling", "MCQ Revision"], "resource_skill": "Operating Systems"},
        ]
    },
    "Core Java": {
        "title": "Java Developer Roadmap",
        "subtitle": "From Java syntax & OOP to Collections, JDBC, Spring Boot, and DSA interviews.",
        "nodes": [
            {"id": "java-1", "step": 1, "level": "Foundation", "title": "Java Syntax & JVM Architecture", "summary": "JDK/JRE/JVM, bytecode, data types, loops, arrays, strings, and String Pool.", "branches": ["String Immutability", "Pass by Value", "Memory Areas"], "resource_skill": "Core Java"},
            {"id": "java-2", "step": 2, "level": "Core", "title": "OOP & SOLID Principles", "summary": "Classes, inheritance, polymorphism, abstraction, encapsulation, interfaces, and SOLID.", "branches": ["Overloading vs Overriding", "Abstract vs Interface", "Composition"], "resource_skill": "OOP Concepts"},
            {"id": "java-3", "step": 3, "level": "Core", "title": "Collections, Generics & Exceptions", "summary": "ArrayList, LinkedList, HashMap internals, TreeSet, Comparable vs Comparator, try-catch-finally.", "branches": ["HashMap Treeification", "Checked vs Unchecked", "Streams API"], "resource_skill": "Core Java"},
            {"id": "java-4", "step": 4, "level": "Intermediate", "title": "Multithreading & Concurrency", "summary": "Thread lifecycle, synchronized, volatile, ExecutorService, CompletableFuture.", "branches": ["Deadlocks", "Locks", "Thread Pools"], "resource_skill": "Core Java"},
            {"id": "java-5", "step": 5, "level": "Intermediate", "title": "SQL, DBMS & JDBC", "summary": "Relational modeling, ACID transactions, joins, indexing, and JDBC connectivity.", "branches": ["PreparedStatement", "Connection Pool", "Normalization"], "resource_skill": "DBMS"},
            {"id": "java-6", "step": 6, "level": "Advanced", "title": "Spring Boot & REST APIs", "summary": "IoC/DI, Spring MVC, Spring Data JPA, JWT security, and JUnit testing.", "branches": ["@Transactional", "DTO Pattern", "Docker Deploy"], "resource_skill": "Spring Boot"},
        ]
    },
    "Data Structures & Algorithms": {
        "title": "DSA Placement Roadmap (roadmap.sh Style)",
        "subtitle": "Structured step-by-step progression from arrays & recursion to graphs and DP.",
        "nodes": [
            {"id": "dsa-1", "step": 1, "level": "Foundation", "title": "Complexity & Core Arrays", "summary": "Big-O notation, sorting basics, prefix sums, two pointers, and sliding window.", "branches": ["Time vs Space", "Kadane's Algorithm", "Binary Search"], "resource_skill": "Data Structures & Algorithms"},
            {"id": "dsa-2", "step": 2, "level": "Core", "title": "Strings, Hashing & Recursion", "summary": "Hash maps/sets, frequency arrays, recursion trees, and backtracking.", "branches": ["Subsequences", "N-Queens", "XOR Tricks"], "resource_skill": "Data Structures & Algorithms"},
            {"id": "dsa-3", "step": 3, "level": "Core", "title": "Linked Lists, Stacks & Queues", "summary": "Fast/slow pointers, monotonic stacks, deque sliding window max, LRU cache.", "branches": ["Cycle Detection", "Next Greater Element", "Design LRU"], "resource_skill": "Data Structures & Algorithms"},
            {"id": "dsa-4", "step": 4, "level": "Intermediate", "title": "Trees, BSTs & Heaps", "summary": "DFS/BFS traversals, LCA, balanced BST properties, priority queues, Top-K patterns.", "branches": ["Diameter", "Heapify O(N)", "Trie Prefix Tree"], "resource_skill": "Data Structures & Algorithms"},
            {"id": "dsa-5", "step": 5, "level": "Advanced", "title": "Graphs & Shortest Paths", "summary": "BFS/DFS, topological sort, DSU/Union-Find, Dijkstra, MST (Kruskal/Prim).", "branches": ["Cycle in Directed", "Bipartite", "Bellman-Ford"], "resource_skill": "Data Structures & Algorithms"},
            {"id": "dsa-6", "step": 6, "level": "Mastery", "title": "Dynamic Programming & Greedy", "summary": "Memoization vs tabulation, 1D/2D DP, knapsack, LIS, LCS, interval greedy.", "branches": ["DP on Trees", "State Compression", "Mock Contests"], "resource_skill": "Data Structures & Algorithms"},
        ]
    },
    "Computer Networks": {
        "title": "Computer Networks Roadmap",
        "subtitle": "Layered understanding from physical links to HTTP/3, TLS, and cloud networking.",
        "nodes": [
            {"id": "cn-1", "step": 1, "level": "Foundation", "title": "OSI & TCP/IP Models", "summary": "Seven OSI layers, encapsulation, hubs, switches, routers, and topology basics.", "branches": ["Layer Functions", "MAC vs IP", "ARP"], "resource_skill": "Computer Networks"},
            {"id": "cn-2", "step": 2, "level": "Core", "title": "IP Addressing & Subnetting", "summary": "IPv4/IPv6, CIDR notation, subnet masks, NAT, and DHCP leases.", "branches": ["Classless Routing", "Private Ranges", "VLSM"], "resource_skill": "Computer Networks"},
            {"id": "cn-3", "step": 3, "level": "Intermediate", "title": "Routing & Data Link Control", "summary": "CRC error detection, CSMA/CD vs CA, Dijkstra/OSPF, Bellman-Ford, BGP.", "branches": ["Sliding Window", "VLANs", "AS Routing"], "resource_skill": "Computer Networks"},
            {"id": "cn-4", "step": 4, "level": "Intermediate", "title": "Transport Layer (TCP & UDP)", "summary": "3-way handshake, flow control, congestion control, sockets, and ports.", "branches": ["Slow Start", "TIME_WAIT", "Head-of-Line"], "resource_skill": "Computer Networks"},
            {"id": "cn-5", "step": 5, "level": "Advanced", "title": "Application Protocols & Security", "summary": "DNS, HTTP/HTTPS, TLS handshake, REST, WebSockets, CDNs, and firewalls.", "branches": ["Symmetric vs Asymmetric", "JWT/Cookies", "CORS"], "resource_skill": "Computer Networks"},
        ]
    },
    "Python": {
        "title": "Python & Backend Roadmap",
        "subtitle": "Clean Python engineering, FastAPI services, SQL integration, and ML readiness.",
        "nodes": [
            {"id": "py-1", "step": 1, "level": "Foundation", "title": "Python Core & Data Structures", "summary": "Lists, tuples, dicts, sets, comprehensions, virtual environments, and pip.", "branches": ["Mutable vs Immutable", "Slicing", "Type Hints"], "resource_skill": "Python"},
            {"id": "py-2", "step": 2, "level": "Core", "title": "OOP, Decorators & Generators", "summary": "Classes, dunder methods, context managers, lazy yield iterators, exception handling.", "branches": ["GIL Tradeoffs", "Closures", "Pytest Basics"], "resource_skill": "Python"},
            {"id": "py-3", "step": 3, "level": "Intermediate", "title": "SQL, ORM & APIs with FastAPI", "summary": "Pydantic v2, SQLAlchemy ORM, async/await endpoints, JWT auth, Swagger UI.", "branches": ["Dependency Injection", "Migrations", "CORS"], "resource_skill": "FastAPI"},
            {"id": "py-4", "step": 4, "level": "Advanced", "title": "Data, ML & Production Deploy", "summary": "Pandas, NumPy, Scikit-Learn pipelines, Docker, cloud hosting, CI/CD.", "branches": ["Render/Railway", "Logging", "Rate Limiting"], "resource_skill": "Machine Learning"},
        ]
    },
    "React.js": {
        "title": "React & Frontend Roadmap",
        "subtitle": "Modern JavaScript, React architecture, state, APIs, and responsive design.",
        "nodes": [
            {"id": "re-1", "step": 1, "level": "Foundation", "title": "HTML, CSS & Tailwind Layouts", "summary": "Semantic HTML, Flexbox, Grid, accessibility, responsive breakpoints, dark mode.", "branches": ["Box Model", "ARIA", "Design Tokens"], "resource_skill": "HTML/CSS"},
            {"id": "re-2", "step": 2, "level": "Core", "title": "Deep JavaScript (ES6+)", "summary": "Closures, event loop, microtasks, promises, async/await, fetch, modules.", "branches": ["Prototypes", "Destructuring", "Immutability"], "resource_skill": "JavaScript"},
            {"id": "re-3", "step": 3, "level": "Core", "title": "React Components & Hooks", "summary": "JSX, props, useState, useEffect, useRef, custom hooks, conditional rendering.", "branches": ["Virtual DOM", "Key Prop", "Lift State"], "resource_skill": "React.js"},
            {"id": "re-4", "step": 4, "level": "Intermediate", "title": "Routing, Forms & Data Fetching", "summary": "React Router v6, Axios interceptors, error/loading states, Context API.", "branches": ["Protected Routes", "SPA Rewrites", "Validation"], "resource_skill": "React.js"},
            {"id": "re-5", "step": 5, "level": "Advanced", "title": "Performance & Deployment", "summary": "useMemo/useCallback, code splitting, TypeScript basics, Vite build, Vercel deploy.", "branches": ["Bundle Audit", "Lighthouse", "Testing"], "resource_skill": "TypeScript"},
        ]
    },
    "DBMS": {
        "title": "DBMS & SQL Roadmap",
        "subtitle": "Relational design, normalization, SQL fluency, indexing, and transactions.",
        "nodes": [
            {"id": "db-1", "step": 1, "level": "Foundation", "title": "ER Modeling & Keys", "summary": "Entities, relationships, cardinality, primary/foreign/candidate keys.", "branches": ["Weak Entities", "Referential Integrity", "Schema"], "resource_skill": "DBMS"},
            {"id": "db-2", "step": 2, "level": "Core", "title": "SQL Mastery", "summary": "DDL/DML, JOINs, GROUP BY, HAVING, subqueries, CTEs, window functions.", "branches": ["LEFT vs INNER", "RANK vs DENSE_RANK", "Views"], "resource_skill": "SQL"},
            {"id": "db-3", "step": 3, "level": "Intermediate", "title": "Functional Dependencies & Normalization", "summary": "1NF, 2NF, 3NF, BCNF, lossless decomposition, avoiding anomalies.", "branches": ["Closure", "Minimal Cover", "Denormalization"], "resource_skill": "DBMS"},
            {"id": "db-4", "step": 4, "level": "Advanced", "title": "Transactions, Concurrency & Indexing", "summary": "ACID, serializability, 2PL, MVCC, deadlocks, B-Tree/Hash indexing, EXPLAIN plans.", "branches": ["Isolation Levels", "WAL Recovery", "Query Tuning"], "resource_skill": "SQL"},
        ]
    },
    "Machine Learning": {
        "title": "AI / ML Engineer Roadmap",
        "subtitle": "From Python & stats intuition to supervised ML, evaluation, and deployment.",
        "nodes": [
            {"id": "ml-1", "step": 1, "level": "Foundation", "title": "Python, NumPy & Pandas", "summary": "Vectorized math, DataFrames, cleaning nulls, exploratory data analysis.", "branches": ["Matplotlib", "Feature Types", "EDA"], "resource_skill": "Python"},
            {"id": "ml-2", "step": 2, "level": "Core", "title": "Probability & Statistics Intuition", "summary": "Distributions, variance, correlation, p-values, Bayes theorem.", "branches": ["Normal Curve", "Expectation", "Hypothesis Tests"], "resource_skill": "Machine Learning"},
            {"id": "ml-3", "step": 3, "level": "Intermediate", "title": "Supervised ML Algorithms", "summary": "Linear/Logistic Regression, Trees, Random Forest, Gradient Boosting, SVM.", "branches": ["Bias-Variance", "L1/L2 Regularization", "Pipelines"], "resource_skill": "Scikit-Learn"},
            {"id": "ml-4", "step": 4, "level": "Intermediate", "title": "Evaluation & Avoiding Leakage", "summary": "Train/val/test split, K-fold CV, Precision/Recall/F1, ROC-AUC, PR-AUC.", "branches": ["Imbalanced Data", "Grid Search", "Calibration"], "resource_skill": "Machine Learning"},
            {"id": "ml-5", "step": 5, "level": "Advanced", "title": "Deep Learning & Serving APIs", "summary": "Neural nets, backpropagation, LLM APIs with safe fallbacks, FastAPI serving.", "branches": ["Transformers", "Evaluation", "Monitoring"], "resource_skill": "FastAPI"},
        ]
    },
}

def get_available_roadmap_skills() -> List[str]:
    return list(ROADMAP_SH_TREES.keys())

def build_roadmap_tree(skill_name: str, progress_map: Dict[str, str]) -> Dict[str, Any]:
    key = (skill_name or "").strip()
    matched_key = None
    for k in ROADMAP_SH_TREES:
        if k.lower() == key.lower():
            matched_key = k
            break
    if not matched_key:
        for k in ROADMAP_SH_TREES:
            if key.lower() in k.lower() or k.lower() in key.lower():
                matched_key = k
                break

    if matched_key:
        tree = ROADMAP_SH_TREES[matched_key]
        nodes_raw = tree["nodes"]
        title = tree["title"]
        subtitle = tree["subtitle"]
        skill_key = matched_key
    else:
        skill_key = key or "Custom Skill"
        title = f"{skill_key} Learning Roadmap"
        subtitle = "Generated step-by-step roadmap with docs and YouTube playlist search."
        nodes_raw = [
            {"id": "c-1", "step": 1, "level": "Foundation", "title": f"{skill_key} Fundamentals", "summary": f"Core concepts, terminology, setup, and syntax of {skill_key}.", "branches": ["Setup", "Core Concepts", "Syntax"], "resource_skill": skill_key},
            {"id": "c-2", "step": 2, "level": "Core", "title": f"Hands-On {skill_key} Patterns", "summary": f"Build small exercises applying {skill_key} idioms and best practices.", "branches": ["Mini Labs", "Debugging", "Edge Cases"], "resource_skill": skill_key},
            {"id": "c-3", "step": 3, "level": "Intermediate", "title": f"Real-World {skill_key} Project", "summary": f"Ship a GitHub repository showcasing {skill_key} solving a practical problem.", "branches": ["Testing", "Documentation", "Deployment"], "resource_skill": skill_key},
            {"id": "c-4", "step": 4, "level": "Mastery", "title": f"Assessment & Interview Prep", "summary": f"Take the 50-question assessment and 10-question HARD mastery check for {skill_key}.", "branches": ["MCQ Check", "Mock Q&A", "Peer Teaching"], "resource_skill": skill_key},
        ]

    nodes = []
    done_count = 0
    for n in nodes_raw:
        status = progress_map.get(n["id"], "Not Started")
        if status == "Done":
            done_count += 1
        bundle = get_embedded_learning_bundle(n["resource_skill"])
        nodes.append({
            **n,
            "status": status,
            "docs": bundle["docs"],
            "playlists": bundle["playlists"],
            "youtube_search_url": bundle["youtube_search_url"],
        })

    pct = round((done_count / len(nodes)) * 100, 1) if nodes else 0.0
    return {
        "skill_key": skill_key,
        "title": title,
        "subtitle": subtitle,
        "total_nodes": len(nodes),
        "completed_nodes": done_count,
        "progress_percentage": pct,
        "nodes": nodes,
    }

import random
from typing import List, Dict, Any

# Rich domain concept library so EVERY category can serve 50 unique, randomized MCQs
# AND every skill can generate a 10-question HARD mastery check on demand.
CATEGORY_CONCEPTS: Dict[str, List[Dict[str, str]]] = {
    "Programming Skills": [
        {"concept": "Encapsulation", "skill": "OOP Concepts", "fact": "bundles data and methods together while restricting direct external access", "wrong": "duplicates memory across threads automatically"},
        {"concept": "Polymorphism", "skill": "OOP Concepts", "fact": "allows a single interface to represent different underlying forms or behaviors", "wrong": "prevents classes from implementing interfaces"},
        {"concept": "Abstraction", "skill": "OOP Concepts", "fact": "exposes essential behavior while hiding internal implementation details", "wrong": "forces all fields to be declared public static"},
        {"concept": "Inheritance", "skill": "OOP Concepts", "fact": "enables a subclass to reuse and extend properties and methods of a superclass", "wrong": "eliminates the need for constructors in child classes"},
        {"concept": "JVM Garbage Collection", "skill": "Core Java", "fact": "automatically reclaims heap memory occupied by unreachable objects", "wrong": "immediately frees local primitive stack variables via finalize()"},
        {"concept": "Java HashMap", "skill": "Core Java", "fact": "provides O(1) average lookup by hashing keys into buckets with treeification on heavy collisions", "wrong": "guarantees sorted iteration order by insertion key"},
        {"concept": "Java ArrayList vs LinkedList", "skill": "Core Java", "fact": "gives O(1) random index access for ArrayList and O(1) node insertion at known iterators for LinkedList", "wrong": "makes LinkedList faster for random index lookups"},
        {"concept": "Java String Immutability", "skill": "Core Java", "fact": "allows safe string pooling, thread safety, and reliable hash caching", "wrong": "modifies the same character array in place on concatenation"},
        {"concept": "Java Checked vs Unchecked Exceptions", "skill": "Core Java", "fact": "requires checked exceptions to be declared or caught at compile time", "wrong": "prevents RuntimeExceptions from being caught with try-catch"},
        {"concept": "Python List vs Tuple", "skill": "Python", "fact": "makes lists mutable sequences and tuples immutable hashable sequences", "wrong": "restricts tuples to numeric values only"},
        {"concept": "Python Generator (yield)", "skill": "Python", "fact": "produces values lazily one at a time to keep memory usage constant", "wrong": "eagerly loads the entire output sequence into RAM"},
        {"concept": "Python Decorator", "skill": "Python", "fact": "wraps a function to extend its behavior without modifying its original source", "wrong": "converts Python bytecode directly into C++ binaries"},
        {"concept": "Python GIL (Global Interpreter Lock)", "skill": "Python", "fact": "allows only one thread to execute Python bytecode at a time in standard CPython", "wrong": "prevents multiprocessing from using multiple CPU cores"},
        {"concept": "Python Dictionary Comprehension", "skill": "Python", "fact": "builds key-value mappings concisely in a single readable expression", "wrong": "sorts dictionary keys automatically in descending order"},
        {"concept": "SOLID Single Responsibility", "skill": "OOP Concepts", "fact": "states a class or module should have only one clear reason to change", "wrong": "requires every program to have exactly one class"},
        {"concept": "SOLID Open/Closed Principle", "skill": "OOP Concepts", "fact": "designs software entities to be open for extension but closed for modification", "wrong": "forbids adding new subclasses to an application"},
        {"concept": "Method Overloading vs Overriding", "skill": "OOP Concepts", "fact": "resolves overloading at compile time and overriding dynamically at runtime", "wrong": "requires overloaded methods to live in separate subclasses"},
        {"concept": "Shallow vs Deep Copy", "skill": "Python", "fact": "duplicates nested mutable objects recursively only in a deep copy", "wrong": "isolates nested list mutations in a shallow copy"},
        {"concept": "Java Streams API", "skill": "Core Java", "fact": "supports declarative, lazy pipelines like filter, map, and reduce over collections", "wrong": "mutates the underlying source collection on every filter call"},
        {"concept": "Closures", "skill": "Programming", "fact": "allow an inner function to retain access to its enclosing lexical scope", "wrong": "destroy outer variables before the inner function can run"},
        {"concept": "Recursion Base Case", "skill": "Programming", "fact": "stops further recursive calls to prevent stack overflow errors", "wrong": "forces tail calls to allocate heap objects indefinitely"},
        {"concept": "Static vs Dynamic Typing", "skill": "Programming", "fact": "checks variable types at compile time in static languages and at runtime in dynamic languages", "wrong": "means dynamically typed languages have no data types at all"},
        {"concept": "Pass by Value vs Reference", "skill": "Programming", "fact": "copies the value or reference handle onto the callee stack frame", "wrong": "guarantees primitives are always mutated globally"},
        {"concept": "Unit Testing", "skill": "Software Engineering", "fact": "verifies small isolated functions or components behave as expected", "wrong": "replaces version control and production monitoring"},
        {"concept": "Exception Finally Block", "skill": "Core Java", "fact": "executes cleanup code whether an exception was thrown or caught", "wrong": "runs only when a catch block fails to match"},
    ],
    "Data Structures and Algorithms": [
        {"concept": "Binary Search", "skill": "Data Structures & Algorithms", "fact": "halves a sorted search space each step for O(log N) lookup time", "wrong": "works directly on unsorted arrays in O(1) time"},
        {"concept": "Stack (LIFO)", "skill": "Data Structures & Algorithms", "fact": "pops the most recently pushed element first, powering call stacks and undo history", "wrong": "removes the oldest inserted element first"},
        {"concept": "Queue (FIFO)", "skill": "Data Structures & Algorithms", "fact": "dequeues elements in the exact order they arrived, ideal for BFS traversal", "wrong": "always returns the maximum element in O(1)"},
        {"concept": "Hash Table", "skill": "Data Structures & Algorithms", "fact": "maps keys to array indices using a hash function for O(1) average access", "wrong": "maintains elements strictly sorted by key"},
        {"concept": "Balanced BST (AVL/Red-Black)", "skill": "Data Structures & Algorithms", "fact": "keeps tree height O(log N) so search, insert, and delete stay logarithmic", "wrong": "degrades to O(N) height on every balanced insert"},
        {"concept": "Min-Heap / Priority Queue", "skill": "Data Structures & Algorithms", "fact": "retrieves the smallest element in O(1) and inserts/extracts in O(log N)", "wrong": "searches arbitrary values in O(1) time"},
        {"concept": "Merge Sort", "skill": "Data Structures & Algorithms", "fact": "uses divide-and-conquer to guarantee O(N log N) time with O(N) auxiliary space", "wrong": "degrades to O(N^2) on already sorted inputs"},
        {"concept": "Quick Sort", "skill": "Data Structures & Algorithms", "fact": "partitions in-place for fast O(N log N) average time but O(N^2) worst case", "wrong": "always guarantees O(N log N) worst-case with a naive first pivot"},
        {"concept": "Breadth-First Search (BFS)", "skill": "Data Structures & Algorithms", "fact": "finds shortest paths in unweighted graphs by exploring level by level using a queue", "wrong": "requires a max-heap to visit adjacent vertices"},
        {"concept": "Depth-First Search (DFS)", "skill": "Data Structures & Algorithms", "fact": "explores as far down each branch as possible using recursion or a stack", "wrong": "guarantees the fewest edges between two nodes in cyclic graphs"},
        {"concept": "Dijkstra's Algorithm", "skill": "Data Structures & Algorithms", "fact": "computes shortest paths from a source in graphs with non-negative edge weights", "wrong": "correctly handles negative weight cycles without modification"},
        {"concept": "Dynamic Programming", "skill": "Data Structures & Algorithms", "fact": "caches overlapping subproblems to avoid redundant exponential recomputation", "wrong": "requires greedy choices to always yield the global optimum"},
        {"concept": "Two Pointers Technique", "skill": "Data Structures & Algorithms", "fact": "reduces nested O(N^2) scans to O(N) on sorted or linear sequences", "wrong": "increases space complexity to O(N^2)"},
        {"concept": "Sliding Window", "skill": "Data Structures & Algorithms", "fact": "tracks a contiguous subarray or substring efficiently in linear time", "wrong": "only works on disconnected graph components"},
        {"concept": "Topological Sort", "skill": "Data Structures & Algorithms", "fact": "orders vertices of a Directed Acyclic Graph (DAG) so dependencies come first", "wrong": "produces a valid linear order even when cycles exist"},
        {"concept": "Trie (Prefix Tree)", "skill": "Data Structures & Algorithms", "fact": "stores strings character by character for fast autocomplete and prefix lookup", "wrong": "hashes full words to hide prefix relationships"},
        {"concept": "Union-Find (DSU)", "skill": "Data Structures & Algorithms", "fact": "tracks disjoint connected components in near-constant amortized time with path compression", "wrong": "is used primarily to sort floating-point arrays"},
        {"concept": "Kadane's Algorithm", "skill": "Data Structures & Algorithms", "fact": "finds the maximum sum contiguous subarray in O(N) time and O(1) space", "wrong": "requires building an N x N matrix"},
        {"concept": "Amortized Analysis", "skill": "Data Structures & Algorithms", "fact": "averages occasional costly operations like vector resizing across many cheap ones", "wrong": "ignores worst-case memory spikes completely"},
        {"concept": "Bit Manipulation (XOR)", "skill": "Data Structures & Algorithms", "fact": "cancels paired duplicate values because x ^ x == 0 and x ^ 0 == x", "wrong": "doubles integer values when applied with zero"},
        {"concept": "Floyd-Warshall Algorithm", "skill": "Data Structures & Algorithms", "fact": "computes all-pairs shortest paths in O(V^3) time using DP", "wrong": "runs in O(V + E) linear time on dense graphs"},
        {"concept": "Kruskal's MST Algorithm", "skill": "Data Structures & Algorithms", "fact": "sorts edges by weight and greedily adds non-cycling edges using DSU", "wrong": "builds a shortest-path tree by ignoring edge weights"},
        {"concept": "Segment Tree", "skill": "Data Structures & Algorithms", "fact": "answers range sum/min queries and point updates both in O(log N) time", "wrong": "requires O(N) time for every single point update"},
        {"concept": "Monotonic Stack", "skill": "Data Structures & Algorithms", "fact": "solves next-greater-element problems efficiently in O(N) time", "wrong": "sorts elements randomly before popping"},
        {"concept": "Memoization vs Tabulation", "skill": "Data Structures & Algorithms", "fact": "implements top-down caching in memoization and bottom-up iteration in tabulation", "wrong": "always uses recursion in bottom-up tabulation"},
    ],
    "Database Management": [
        {"concept": "ACID Atomicity", "skill": "DBMS", "fact": "ensures a transaction executes completely or rolls back entirely on failure", "wrong": "allows half-completed transfers to persist"},
        {"concept": "ACID Consistency", "skill": "DBMS", "fact": "moves the database from one valid state preserving constraints to another", "wrong": "disables foreign key checks during commits"},
        {"concept": "ACID Isolation", "skill": "DBMS", "fact": "prevents concurrent transactions from seeing inconsistent intermediate states", "wrong": "locks the entire database server off the network"},
        {"concept": "ACID Durability", "skill": "DBMS", "fact": "guarantees committed data survives power failures via write-ahead logging", "wrong": "stores committed rows strictly in volatile CPU cache"},
        {"concept": "WHERE vs HAVING", "skill": "SQL", "fact": "filters individual rows before grouping with WHERE and aggregated groups with HAVING", "wrong": "allows SUM() conditions inside WHERE directly"},
        {"concept": "Primary Key", "skill": "SQL", "fact": "uniquely identifies every row in a table and cannot contain NULL values", "wrong": "permits duplicate values as long as they are indexed"},
        {"concept": "Foreign Key", "skill": "DBMS", "fact": "enforces referential integrity by linking rows to a parent table's primary key", "wrong": "automatically encrypts text columns"},
        {"concept": "1NF (First Normal Form)", "skill": "DBMS", "fact": "requires atomic single-valued attributes with no repeating groups", "wrong": "stores comma-separated lists inside one cell"},
        {"concept": "2NF (Second Normal Form)", "skill": "DBMS", "fact": "eliminates partial dependencies on part of a composite primary key", "wrong": "removes all primary keys from the schema"},
        {"concept": "3NF (Third Normal Form)", "skill": "DBMS", "fact": "removes transitive dependencies of non-key attributes on other non-key attributes", "wrong": "merges every table into one giant table"},
        {"concept": "BCNF", "skill": "DBMS", "fact": "requires every determinant of a functional dependency to be a super key", "wrong": "relaxes 3NF by allowing redundant update anomalies"},
        {"concept": "B-Tree Index", "skill": "SQL", "fact": "speeds up range and equality lookups to O(log N) with modest write overhead", "wrong": "makes INSERT operations faster by skipping disk writes"},
        {"concept": "INNER JOIN", "skill": "SQL", "fact": "returns only rows that satisfy the join condition in both tables", "wrong": "keeps unmatched rows from both tables filled with zeros"},
        {"concept": "LEFT OUTER JOIN", "skill": "SQL", "fact": "preserves all rows from the left table and fills unmatched right columns with NULL", "wrong": "drops left rows that lack a matching right record"},
        {"concept": "GROUP BY Clause", "skill": "SQL", "fact": "collapses rows sharing column values so aggregate functions can summarize them", "wrong": "replaces ORDER BY for sorting results alphabetically"},
        {"concept": "SQL Window Functions (RANK/ROW_NUMBER)", "skill": "SQL", "fact": "compute rankings or running totals across partitions without collapsing rows", "wrong": "delete duplicate rows from the source table automatically"},
        {"concept": "Deadlock in DBMS", "skill": "DBMS", "fact": "occurs when two transactions wait cyclically for locks held by each other", "wrong": "happens only on read-only SELECT statements"},
        {"concept": "Two-Phase Locking (2PL)", "skill": "DBMS", "fact": "separates lock acquisition (growing) from release (shrinking) to ensure serializability", "wrong": "releases locks before reading modified tuples"},
        {"concept": "MVCC", "skill": "DBMS", "fact": "lets readers access consistent snapshots without blocking concurrent writers", "wrong": "drops older table indexes on every transaction"},
        {"concept": "Query Execution Plan (EXPLAIN)", "skill": "SQL", "fact": "reveals sequential scans, index usage, join strategies, and estimated cost", "wrong": "rewrites frontend CSS layouts automatically"},
        {"concept": "SQL Injection Prevention", "skill": "SQL", "fact": "uses parameterized prepared statements so user input is never parsed as SQL code", "wrong": "relies on string concatenation with quotes"},
        {"concept": "DELETE vs TRUNCATE", "skill": "SQL", "fact": "removes specific rows with WHERE in DELETE while TRUNCATE clears the whole table quickly", "wrong": "drops the table schema definition permanently in DELETE"},
        {"concept": "Composite Index Leftmost Prefix", "skill": "SQL", "fact": "accelerates queries matching the leading columns of the index definition", "wrong": "optimizes searches only on the last column listed"},
        {"concept": "NoSQL vs Relational", "skill": "DBMS", "fact": "trades strict joins/schemas for flexible documents and horizontal scalability in NoSQL", "wrong": "eliminates the CAP theorem in distributed stores"},
        {"concept": "CAP Theorem", "skill": "DBMS", "fact": "states a partitioned distributed store must trade off Consistency against Availability", "wrong": "guarantees all three properties simultaneously during network splits"},
    ],
    "Operating Systems": [
        {"concept": "Process vs Thread", "skill": "Operating Systems", "fact": "isolates virtual memory per process while threads share heap/code within a process", "wrong": "gives every thread its own completely isolated disk partition"},
        {"concept": "Context Switching", "skill": "Operating Systems", "fact": "saves and restores CPU registers and PCB state when switching tasks", "wrong": "executes useful user instructions during the switch overhead"},
        {"concept": "Coffman Deadlock Conditions", "skill": "Operating Systems", "fact": "require mutual exclusion, hold-and-wait, no preemption, and circular wait simultaneously", "wrong": "trigger deadlock even when preemption is enabled"},
        {"concept": "Banker's Algorithm", "skill": "Operating Systems", "fact": "tests for a safe execution sequence to avoid unsafe deadlock states", "wrong": "preempts CPU registers every millisecond"},
        {"concept": "Paging", "skill": "Operating Systems", "fact": "splits memory into fixed-size pages and frames to eliminate external fragmentation", "wrong": "completely removes internal fragmentation in every process"},
        {"concept": "Segmentation", "skill": "Operating Systems", "fact": "divides memory into variable-sized logical units like code, stack, and heap", "wrong": "requires all segments to be strictly identical in byte size"},
        {"concept": "TLB (Translation Lookaside Buffer)", "skill": "Operating Systems", "fact": "caches recent virtual-to-physical page translations for rapid address lookup", "wrong": "stores user password hashes in the kernel"},
        {"concept": "Thrashing", "skill": "Operating Systems", "fact": "occurs when the OS spends more time swapping pages than executing processes", "wrong": "speeds up disk I/O by disabling virtual memory"},
        {"concept": "LRU Page Replacement", "skill": "Operating Systems", "fact": "evicts the page that has not been referenced for the longest time", "wrong": "always evicts the most frequently accessed page"},
        {"concept": "Belady's Anomaly", "skill": "Operating Systems", "fact": "increases page faults when more frames are given under FIFO replacement", "wrong": "occurs frequently under optimal and LRU algorithms"},
        {"concept": "Round Robin Scheduling", "skill": "Operating Systems", "fact": "allocates equal time quanta cyclically for fair response time in time-sharing systems", "wrong": "causes indefinite starvation of short interactive jobs"},
        {"concept": "SJF (Shortest Job First)", "skill": "Operating Systems", "fact": "minimizes average waiting time theoretically but risks starving long jobs", "wrong": "ignores burst time estimates completely"},
        {"concept": "Mutex vs Semaphore", "skill": "Operating Systems", "fact": "grants ownership-based binary locking via mutex while semaphores coordinate via integer counters", "wrong": "allows any thread to unlock a mutex owned by another safely"},
        {"concept": "Critical Section Problem", "skill": "Operating Systems", "fact": "requires mutual exclusion, progress, and bounded waiting", "wrong": "permits multiple writers to corrupt shared state simultaneously"},
        {"concept": "Race Condition", "skill": "Operating Systems", "fact": "produces non-deterministic outcomes depending on concurrent thread timing", "wrong": "occurs only in single-threaded batch scripts"},
        {"concept": "System Calls (User vs Kernel Mode)", "skill": "Operating Systems", "fact": "trap safely from user space into privileged kernel mode for OS services", "wrong": "let untrusted apps overwrite page tables directly"},
        {"concept": "Virtual Memory", "skill": "Operating Systems", "fact": "lets programs address more memory than physically installed RAM using disk backing", "wrong": "eliminates the need for physical RAM entirely"},
        {"concept": "Fork() System Call", "skill": "Operating Systems", "fact": "creates a child process returning 0 to the child and the child's PID to the parent", "wrong": "terminates the parent process before spawning the child"},
        {"concept": "Zombie vs Orphan Process", "skill": "Operating Systems", "fact": "leaves an exited child awaiting wait() as zombie, while init adopts an orphan", "wrong": "turns deadlocked threads into swap partitions"},
        {"concept": "Producer-Consumer Problem", "skill": "Operating Systems", "fact": "synchronizes bounded buffer access using empty, full, and mutex semaphores", "wrong": "removes buffer bounds by discarding unread items"},
        {"concept": "SSTF Disk Scheduling", "skill": "Operating Systems", "fact": "services the pending cylinder request closest to the current disk head position", "wrong": "moves the head strictly from cylinder 0 to max ignoring requests"},
        {"concept": "Demand Paging", "skill": "Operating Systems", "fact": "loads pages into physical RAM only when accessed and a page fault occurs", "wrong": "copies the entire executable disk image before main() runs"},
        {"concept": "Spooling", "skill": "Operating Systems", "fact": "buffers I/O jobs on disk so slow devices like printers work asynchronously", "wrong": "prevents the CPU from switching processes during printing"},
        {"concept": "IPC (Pipes & Shared Memory)", "skill": "Operating Systems", "fact": "enables processes to exchange data with shared memory offering lowest copy overhead", "wrong": "blocks all network sockets permanently"},
        {"concept": "Aging in CPU Scheduling", "skill": "Operating Systems", "fact": "gradually raises priority of long-waiting processes to prevent starvation", "wrong": "lowers priority of waiting tasks until they exit"},
    ],
    "Computer Networks": [
        {"concept": "OSI Network Layer (Layer 3)", "skill": "Computer Networks", "fact": "handles logical IP addressing and packet routing across networks", "wrong": "encodes electrical voltage pulses on physical cables"},
        {"concept": "OSI Transport Layer (Layer 4)", "skill": "Computer Networks", "fact": "provides end-to-end process delivery via ports using TCP or UDP", "wrong": "assigns MAC addresses to Ethernet frames"},
        {"concept": "TCP 3-Way Handshake", "skill": "Computer Networks", "fact": "establishes reliable connections using SYN, SYN-ACK, and ACK packets", "wrong": "closes connections immediately using only UDP datagrams"},
        {"concept": "TCP vs UDP", "skill": "Computer Networks", "fact": "guarantees ordered reliable delivery in TCP while UDP offers low-overhead best-effort packets", "wrong": "retransmits lost packets automatically in UDP"},
        {"concept": "DNS (Domain Name System)", "skill": "Computer Networks", "fact": "resolves human-readable domain names into numerical IP addresses", "wrong": "encrypts HTTP response payloads directly"},
        {"concept": "HTTP vs HTTPS", "skill": "Computer Networks", "fact": "secures HTTP traffic with TLS/SSL encryption and server authentication in HTTPS", "wrong": "uses port 21 for encrypted browser traffic"},
        {"concept": "HTTP Status Codes (2xx/4xx/5xx)", "skill": "Computer Networks", "fact": "signal success (200), client errors (400/401/404), and server errors (500)", "wrong": "indicate browser CSS parsing errors in 500 responses"},
        {"concept": "Subnetting (CIDR)", "skill": "Computer Networks", "fact": "divides IP blocks efficiently into smaller networks to reduce address waste", "wrong": "replaces physical routers with HTML links"},
        {"concept": "ARP (Address Resolution Protocol)", "skill": "Computer Networks", "fact": "maps a known IPv4 address to its corresponding local MAC address", "wrong": "converts domain names to IPv6 addresses globally"},
        {"concept": "DHCP", "skill": "Computer Networks", "fact": "automatically assigns IP addresses, subnet masks, and gateways to joining hosts", "wrong": "filters spam email attachments"},
        {"concept": "NAT (Network Address Translation)", "skill": "Computer Networks", "fact": "maps multiple private LAN addresses to public IPv4 addresses at the router", "wrong": "eliminates the need for firewalls everywhere"},
        {"concept": "TCP Congestion Control", "skill": "Computer Networks", "fact": "uses slow start, congestion avoidance, and window backoff on packet loss", "wrong": "doubles transmission speed infinitely after timeouts"},
        {"concept": "Flow Control (Sliding Window)", "skill": "Computer Networks", "fact": "prevents a fast sender from overwhelming a slower receiver's buffer", "wrong": "blocks all routers from forwarding ICMP traffic"},
        {"concept": "CSMA/CD vs CSMA/CA", "skill": "Computer Networks", "fact": "detects collisions on wired Ethernet while wireless Wi-Fi avoids them beforehand", "wrong": "runs inside HTTP JSON bodies"},
        {"concept": "Routing: OSPF vs BGP", "skill": "Computer Networks", "fact": "routes inside an autonomous system with OSPF (link-state) and between ASes with BGP", "wrong": "uses BGP solely for home Bluetooth pairing"},
        {"concept": "Socket (IP + Port)", "skill": "Computer Networks", "fact": "uniquely identifies a network communication endpoint for a process", "wrong": "stores SQL tables inside Ethernet switches"},
        {"concept": "REST Statelessness", "skill": "REST APIs", "fact": "requires each HTTP request to carry all context needed without server session memory", "wrong": "forces clients to keep raw TCP shells open forever"},
        {"concept": "Cookies vs Sessions vs JWT", "skill": "Computer Networks", "fact": "stores self-contained signed claims in JWT vs server-side lookup IDs in sessions", "wrong": "encrypts passwords inside plaintext URL paths"},
        {"concept": "CDN (Content Delivery Network)", "skill": "Computer Networks", "fact": "caches static assets at edge locations close to users to cut latency", "wrong": "replaces relational ACID database servers"},
        {"concept": "Load Balancer", "skill": "System Design", "fact": "distributes incoming client traffic across healthy backend instances", "wrong": "turns multi-region clusters into a single point of failure"},
        {"concept": "WebSocket vs HTTP Polling", "skill": "Computer Networks", "fact": "maintains a full-duplex persistent channel for real-time bidirectional events", "wrong": "closes and re-handshakes the connection after every byte"},
        {"concept": "CRC (Cyclic Redundancy Check)", "skill": "Computer Networks", "fact": "detects frame transmission bit errors at the Data Link layer", "wrong": "encrypts TLS private keys"},
        {"concept": "Switch vs Hub", "skill": "Computer Networks", "fact": "forwards frames intelligently via MAC tables on switches while hubs broadcast everywhere", "wrong": "operates hubs at the Application layer"},
        {"concept": "IPv4 vs IPv6", "skill": "Computer Networks", "fact": "expands addressing from 32 bits (IPv4) to 128 bits (IPv6)", "wrong": "shrinks address space to 16 bits in IPv6"},
        {"concept": "Symmetric vs Asymmetric Encryption", "skill": "Computer Networks", "fact": "uses one shared key in symmetric crypto vs public/private key pairs in asymmetric crypto", "wrong": "shares the private decryption key publicly with every client"},
    ],
}

# Map extra categories cleanly to rich concept pools (and extend with topic variations to hit 50 unique questions)
CATEGORY_ALIAS = {
    "Web Development": ("Programming Skills", "Web Development"),
    "Software Engineering": ("Operating Systems", "Software Engineering"),
    "Artificial Intelligence / Machine Learning": ("Database Management", "Machine Learning"),
    "Communication Skills": ("Programming Skills", "Communication"),
    "Problem-Solving": ("Data Structures and Algorithms", "Problem Solving"),
}

EXTRA_DOMAIN_CONCEPTS: Dict[str, List[Dict[str, str]]] = {
    "Web Development": [
        {"concept": "React Virtual DOM", "skill": "React.js", "fact": "diffs lightweight in-memory UI trees and batches minimal real DOM mutations", "wrong": "reloads the full browser page on every setState call"},
        {"concept": "React useEffect Hook", "skill": "React.js", "fact": "runs side effects such as API calls or subscriptions after rendering", "wrong": "replaces HTML anchor tags with CSS grids"},
        {"concept": "React useMemo / useCallback", "skill": "React.js", "fact": "memoizes expensive values and function references to avoid unnecessary renders", "wrong": "persists state permanently in PostgreSQL"},
        {"concept": "CORS (Cross-Origin Resource Sharing)", "skill": "REST APIs", "fact": "uses HTTP response headers to authorize browser requests across origins", "wrong": "disables HTTPS certificates automatically"},
        {"concept": "HTTP Idempotency (PUT vs POST)", "skill": "REST APIs", "fact": "makes repeated identical PUT requests yield the same state, unlike POST creation", "wrong": "makes POST strictly read-only"},
        {"concept": "CSS Flexbox vs Grid", "skill": "HTML/CSS", "fact": "excels at 1D row/column alignment in Flexbox and 2D layouts in Grid", "wrong": "runs SQL joins directly inside stylesheets"},
        {"concept": "JavaScript Event Loop", "skill": "JavaScript", "fact": "drains the microtask queue (Promises) before picking the next macrotask", "wrong": "executes all setTimeout callbacks synchronously on creation"},
        {"concept": "JavaScript Promises & async/await", "skill": "JavaScript", "fact": "manages asynchronous operations cleanly without deeply nested callbacks", "wrong": "blocks the main browser UI thread until networks reply"},
        {"concept": "Semantic HTML", "skill": "HTML/CSS", "fact": "improves accessibility and SEO with meaningful tags like header, main, and nav", "wrong": "replaces every tag exclusively with nested div elements"},
        {"concept": "SPA Client-Side Routing", "skill": "React.js", "fact": "updates views using History API without full page reloads (needs host rewrites)", "wrong": "prevents deep URL links from ever working"},
    ],
    "Artificial Intelligence / Machine Learning": [
        {"concept": "Overfitting", "skill": "Machine Learning", "fact": "memorizes training noise, causing low training error and high validation error", "wrong": "yields identical low accuracy on both train and test sets"},
        {"concept": "Underfitting", "skill": "Machine Learning", "fact": "fails to capture underlying patterns due to excessive bias or simplicity", "wrong": "achieves 100% validation accuracy immediately"},
        {"concept": "Bias-Variance Tradeoff", "skill": "Machine Learning", "fact": "balances model simplicity against sensitivity to training fluctuations", "wrong": "removes the need for a validation split"},
        {"concept": "F1-Score & Precision/Recall", "skill": "Scikit-Learn", "fact": "evaluates imbalanced classification more reliably than raw accuracy", "wrong": "measures continuous house price error in dollars"},
        {"concept": "Train / Validation / Test Split", "skill": "Machine Learning", "fact": "prevents data leakage by tuning hyperparameters on validation and scoring once on test", "wrong": "trains the model directly on test labels for higher accuracy"},
        {"concept": "Cross-Validation (K-Fold)", "skill": "Scikit-Learn", "fact": "evaluates generalization robustly across K rotating data folds", "wrong": "duplicates the same test row K times inside training"},
        {"concept": "Feature Scaling", "skill": "Scikit-Learn", "fact": "normalizes feature ranges so distance-based models like KNN/SVM stay balanced", "wrong": "deletes categorical columns permanently"},
        {"concept": "Gradient Descent", "skill": "Machine Learning", "fact": "updates weights iteratively opposite to the loss gradient scaled by learning rate", "wrong": "solves non-convex neural nets instantaneously by sorting rows"},
        {"concept": "Random Forest", "skill": "Scikit-Learn", "fact": "aggregates bootstrapped decision trees with feature randomness to lower variance", "wrong": "trains strictly one linear line on the data"},
        {"concept": "Regularization (L1/L2)", "skill": "Machine Learning", "fact": "penalizes large model weights to curb overfitting and improve generalization", "wrong": "increases model complexity arbitrarily"},
    ],
}

def _build_50_pool(category: str) -> List[Dict[str, Any]]:
    """Builds 50 distinct topic-relevant MCQ questions for any category."""
    base_concepts: List[Dict[str, str]] = []
    if category in EXTRA_DOMAIN_CONCEPTS:
        base_concepts.extend(EXTRA_DOMAIN_CONCEPTS[category])
    if category in CATEGORY_CONCEPTS:
        base_concepts.extend(CATEGORY_CONCEPTS[category])
    if len(base_concepts) < 25:
        fallback_cat = CATEGORY_ALIAS.get(category, ("Programming Skills", category))[0]
        for c in CATEGORY_CONCEPTS.get(fallback_cat, CATEGORY_CONCEPTS["Programming Skills"]):
            if c not in base_concepts:
                base_concepts.append(c)

    base_concepts = base_concepts[:25]
    questions: List[Dict[str, Any]] = []
    qid = 1000 + (abs(hash(category)) % 500) * 100

    # Round 1: Conceptual definition questions (25 unique items)
    for i, item in enumerate(base_concepts):
        alt_wrong_1 = base_concepts[(i + 3) % len(base_concepts)]["wrong"]
        alt_wrong_2 = base_concepts[(i + 7) % len(base_concepts)]["fact"]
        if alt_wrong_1 == item["wrong"]:
            alt_wrong_1 = "disables runtime error handling across the entire system"
        if alt_wrong_2 == item["fact"]:
            alt_wrong_2 = "requires manual memory defragmentation every second"

        questions.append({
            "id": qid,
            "category": category,
            "skill_tag": item["skill"],
            "difficulty": "Intermediate" if i % 2 == 0 else "Beginner",
            "question_text": f"Which statement best describes '{item['concept']}'?",
            "options": [
                f"It {item['fact']}.",
                f"It {item['wrong']}.",
                f"It {alt_wrong_1}.",
                f"In practice, it primarily {alt_wrong_2}."
            ],
            "correct_answer": f"It {item['fact']}.",
            "explanation": f"{item['concept']} {item['fact']}."
        })
        qid += 1

    # Round 2: Reverse / Scenario / Interview application questions (25 unique items -> 50 total)
    for i, item in enumerate(base_concepts):
        d1 = base_concepts[(i + 2) % len(base_concepts)]["concept"]
        d2 = base_concepts[(i + 5) % len(base_concepts)]["concept"]
        d3 = base_concepts[(i + 9) % len(base_concepts)]["concept"]
        # Ensure unique options
        options = [item["concept"]]
        for d in [d1, d2, d3, "Legacy Polling", "Static Allocation", "Linear Scan"]:
            if d not in options and len(options) < 4:
                options.append(d)

        questions.append({
            "id": qid,
            "category": category,
            "skill_tag": item["skill"],
            "difficulty": "Hard" if i % 3 == 0 else "Intermediate",
            "question_text": f"In a real-world engineering scenario, which concept {item['fact']}?",
            "options": options,
            "correct_answer": item["concept"],
            "explanation": f"Correct answer: {item['concept']} — it {item['fact']}."
        })
        qid += 1

    return questions[:50]

def get_randomized_assessment(category: str, count: int = 50, seed: int = None) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    pool = _build_50_pool(category)
    rng.shuffle(pool)
    selected = pool[:count]
    # Also shuffle option order on every attempt
    randomized = []
    for q in selected:
        opts = list(q["options"])
        rng.shuffle(opts)
        randomized.append({**q, "options": opts})
    return randomized

def evaluate_generated_answers(category: str, answers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Scores submitted answers from the 50-question dynamic bank using deterministic IDs."""
    pool_map = {q["id"]: q for q in _build_50_pool(category)}
    correct_count = 0
    valid_count = 0
    skill_perf: Dict[str, Dict[str, int]] = {}
    review = []

    for ans in answers:
        qid = ans.get("question_id")
        selected = str(ans.get("selected_answer", "")).strip()
        q = pool_map.get(qid)
        if not q:
            continue
        valid_count += 1
        is_correct = selected.lower() == q["correct_answer"].strip().lower()
        if is_correct:
            correct_count += 1
        tag = q["skill_tag"]
        skill_perf.setdefault(tag, {"correct": 0, "total": 0})
        skill_perf[tag]["total"] += 1
        if is_correct:
            skill_perf[tag]["correct"] += 1
        review.append({
            "question_id": qid,
            "skill_tag": tag,
            "question_text": q["question_text"],
            "selected_answer": selected,
            "correct_answer": q["correct_answer"],
            "is_correct": is_correct,
            "explanation": q["explanation"],
        })

    return {
        "valid_count": valid_count,
        "correct_count": correct_count,
        "skill_performance": skill_perf,
        "question_review": review,
    }

def _build_hard_mastery_pool(skill_name: str) -> List[Dict[str, Any]]:
    """Generates 10 HARD mastery verification questions targeted at a specific skill."""
    key = (skill_name or "").strip().lower()
    matched: List[Dict[str, str]] = []
    for pool in list(CATEGORY_CONCEPTS.values()) + list(EXTRA_DOMAIN_CONCEPTS.values()):
        for item in pool:
            if key in item["skill"].lower() or key in item["concept"].lower() or item["skill"].lower() in key:
                if item not in matched:
                    matched.append(item)

    if len(matched) < 5:
        # Broaden using CS fundamentals
        for item in CATEGORY_CONCEPTS["Programming Skills"] + CATEGORY_CONCEPTS["Data Structures and Algorithms"]:
            if item not in matched:
                matched.append(item)
            if len(matched) >= 10:
                break

    questions = []
    qid = 9000 + (abs(hash(key)) % 900)
    prompts = [
        "Production Debugging (Hard): Which statement about '{c}' holds true under scale or failure conditions?",
        "Architecture Tradeoff (Hard): Why would a senior engineer rely on '{c}' instead of a naive alternative?",
        "Edge-Case Verification (Hard): Select the technically accurate claim regarding '{c}'.",
    ]
    for i in range(10):
        item = matched[i % len(matched)]
        alt_wrong = matched[(i + 2) % len(matched)]["wrong"]
        alt_fact = matched[(i + 4) % len(matched)]["fact"]
        if alt_wrong == item["wrong"]:
            alt_wrong = "violates correctness invariants silently whenever concurrency increases"
        prompt = prompts[i % len(prompts)].format(c=item["concept"])
        if i >= len(matched):
            prompt = f"Applied Scenario #{i + 1} (Hard): Which option identifies the exact role of '{item['concept']}' in {skill_name}?"
        opts = [
            f"It {item['fact']}.",
            f"It {item['wrong']}.",
            f"It {alt_wrong}.",
            f"It guarantees zero latency because it {alt_fact}."
        ]
        questions.append({
            "id": qid + i,
            "skill_name": skill_name,
            "concept": item["concept"],
            "difficulty": "Hard",
            "question_text": prompt,
            "options": opts,
            "correct_answer": f"It {item['fact']}.",
            "explanation": f"{item['concept']} {item['fact']}."
        })
    return questions

def start_mastery_check(skill_name: str, seed: int = None) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    qs = _build_hard_mastery_pool(skill_name)
    rng.shuffle(qs)
    out = []
    for q in qs:
        opts = list(q["options"])
        rng.shuffle(opts)
        out.append({
            "id": q["id"],
            "concept": q["concept"],
            "difficulty": "Hard",
            "question_text": q["question_text"],
            "options": opts,
        })
    return out

def score_mastery_check(skill_name: str, answers: List[Dict[str, Any]]) -> Dict[str, Any]:
    pool_map = {q["id"]: q for q in _build_hard_mastery_pool(skill_name)}
    correct = 0
    total = 0
    weak_concepts = []
    review = []
    for ans in answers:
        q = pool_map.get(ans.get("question_id"))
        if not q:
            continue
        total += 1
        selected = str(ans.get("selected_answer", "")).strip()
        is_ok = selected.lower() == q["correct_answer"].strip().lower()
        if is_ok:
            correct += 1
        else:
            weak_concepts.append(q["concept"])
        review.append({
            "question_id": q["id"],
            "concept": q["concept"],
            "question_text": q["question_text"],
            "selected_answer": selected,
            "correct_answer": q["correct_answer"],
            "is_correct": is_ok,
            "explanation": q["explanation"],
        })

    pct = round((correct / total) * 100, 1) if total > 0 else 0.0
    passed = total > 0 and correct >= 7  # 7/10 HARD mastery threshold
    return {
        "skill_name": skill_name,
        "score": correct,
        "total": total,
        "percentage": pct,
        "passed": passed,
        "weak_concepts": list(dict.fromkeys(weak_concepts)),
        "review": review,
    }

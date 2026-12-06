import urllib.request
import json
import time

test_domain_queries = [
    "What is the syllabus of B.Sc Nursing for all semesters and how many semesters are there for B.Sc Nursing?",
    "How many vacant seats were available in Madras Medical College for B.Sc Nursing in Round 1?"
]

print("Testing Domain RAG queries to ensure zero regressions...\n")

for q in test_domain_queries:
    t0 = time.time()
    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/chat",
        data=json.dumps({"question": q}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Origin": "http://127.0.0.1:5173"
        }
    )
    with urllib.request.urlopen(req, timeout=120) as res:
        dur = round(time.time() - t0, 2)
        data = json.loads(res.read().decode("utf-8"))
        ans = data.get("answer", "").strip().replace("\n", " ")[:150]
        sources = data.get("sources", [])
        print(f"Query: {q[:45]}...")
        print(f"Status: {res.status} | Time: {dur}s | Sources: {sources}")
        print(f"Answer: {ans}...\n")


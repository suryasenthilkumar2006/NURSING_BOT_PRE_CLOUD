import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

QUESTIONS = [
    {
        "id": "CASE_1",
        "name": "GNM Eligibility",
        "query": "What is the eligibility for GNM nursing?"
    },
    {
        "id": "CASE_2",
        "name": "Arts Student GNM Eligibility",
        "query": "Can an Arts student apply for GNM in Tamil Nadu?"
    },
    {
        "id": "CASE_3",
        "name": "Career Opportunities after B.Sc Nursing",
        "query": "What are the career opportunities after B.Sc Nursing?"
    },
    {
        "id": "CASE_4",
        "name": "Post Basic B.Sc Nursing Eligibility & Nature",
        "query": "What is Post Basic B.Sc Nursing?"
    },
    {
        "id": "CASE_5",
        "name": "M.Sc Nursing Eligibility",
        "query": "What are the eligibility requirements for M.Sc Nursing?"
    },
    {
        "id": "CASE_6A",
        "name": "Boys Studying Nursing (General)",
        "query": "Can a boy study nursing in India?"
    },
    {
        "id": "CASE_6B",
        "name": "Boys Studying B.Sc Nursing",
        "query": "Can a boy study B.Sc Nursing in India?"
    }
]

print("=== LIVE RESPONSE QUALITY AUDIT - TRACING 6 TEST CASES ===")
results = []

for item in QUESTIONS:
    cid = item["id"]
    name = item["name"]
    q = item["query"]
    session_id = f"audit_trace_{cid}_{int(time.time()*1000)}"
    print(f"\n[{cid}] {name}")
    print(f"Query: '{q}'")
    
    t0 = time.time()
    try:
        resp = requests.post(
            f"{BASE_URL}/api/chat",
            json={"question": q, "session_id": session_id},
            timeout=180
        )
        latency = round((time.time() - t0) * 1000, 2)
        if resp.status_code == 200:
            data = resp.json()
            ans = data.get("answer", "")
            sources = data.get("sources", [])
            print(f"Latency: {latency} ms")
            print(f"Sources: {sources}")
            print(f"Answer:\n{ans}\n")
            results.append({
                "id": cid,
                "name": name,
                "query": q,
                "session_id": session_id,
                "latency_ms": latency,
                "sources": sources,
                "answer": ans
            })
        else:
            print(f"HTTP {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

with open("scratch/live_audit_responses.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nAudit responses saved to scratch/live_audit_responses.json")


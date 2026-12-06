import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

QUESTIONS = [
    "How many years is B.Sc Nursing?",
    "How many semesters are there in B.Sc Nursing?",
    "What is the eligibility for GNM nursing?",
    "Can an Arts student apply for GNM in Tamil Nadu?",
    "What are the career opportunities after B.Sc Nursing?",
    "What is Post Basic B.Sc Nursing?",
    "What are the eligibility requirements for M.Sc Nursing?"
]

print("=== BASELINE TEST (BEFORE 12.3.2 CHANGES) ===")
results = []
for q in QUESTIONS:
    t0 = time.time()
    try:
        resp = requests.post(
            f"{BASE_URL}/api/chat",
            json={"question": q, "session_id": f"baseline_{int(time.time()*1000)}"},
            timeout=120
        )
        latency = round((time.time() - t0) * 1000, 2)
        if resp.status_code == 200:
            data = resp.json()
            ans = data.get("answer", "")
            sources = data.get("sources", [])
            results.append({
                "question": q,
                "answer": ans,
                "sources": sources,
                "latency_ms": latency,
                "status": "success"
            })
            print(f"\n[Q]: {q} ({latency} ms)")
            print(f"[Sources]: {sources}")
            print(f"[A]: {ans[:200]}...")
        else:
            print(f"Error {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"Failed {q}: {e}")

with open("scratch/baseline_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("\nSaved baseline results to scratch/baseline_results.json")


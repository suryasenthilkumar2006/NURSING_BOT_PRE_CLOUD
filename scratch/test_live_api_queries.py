import requests
import json
import uuid

API_URL = "http://127.0.0.1:8000/api/chat"

test_cases = [
    {
        "id": "T01_MSC_ELIGIBILITY",
        "question": "What are the eligibility requirements for M.Sc Nursing?",
        "check": lambda ans, sources: (
            "b.sc" in ans.lower() and
            "55%" in ans.lower() and
            "teaching experience" not in ans.lower() and
            "ph.d" not in ans.lower() and
            "principal" not in ans.lower()
        )
    },
    {
        "id": "T02_ASST_PROF_QUALIFICATIONS",
        "question": "What qualifications are required to become an Assistant Professor in Nursing?",
        "check": lambda ans, sources: (
            ("m.sc" in ans.lower() or "msc" in ans.lower()) and
            ("3 years" in ans.lower() or "teaching" in ans.lower())
        )
    },
    {
        "id": "T03_ARTS_GNM_TN",
        "question": "Can an Arts student apply for GNM in Tamil Nadu?",
        "check": lambda ans, sources: (
            "yes" in ans.lower()[:50]
        )
    },
    {
        "id": "T04_GNM_TO_MSC",
        "question": "Can a GNM graduate apply for M.Sc Nursing?",
        "check": lambda ans, sources: (
            ("cannot" in ans.lower() or "no" in ans.lower()[:50]) and
            "post basic" in ans.lower()
        )
    },
    {
        "id": "T05_BOY_NURSING",
        "question": "Can a boy study nursing in India?",
        "check": lambda ans, sources: (
            "yes" in ans.lower()[:50]
        )
    },
    {
        "id": "T06_BSC_DURATION",
        "question": "How many years is B.Sc Nursing?",
        "check": lambda ans, sources: (
            "4" in ans or "four" in ans.lower() or "8" in ans or "eight" in ans.lower()
        )
    }
]

print("Starting Live API Verification...\n" + "="*80)
results = []

for tc in test_cases:
    session_id = str(uuid.uuid4())
    payload = {
        "question": tc["question"],
        "session_id": session_id
    }
    
    try:
        resp = requests.post(API_URL, json=payload, timeout=90)
        resp.raise_for_status()
        data = resp.json()
        
        answer = data.get("answer", "")
        sources = data.get("sources", [])
        passed = tc["check"](answer, sources)
        
        results.append({
            "id": tc["id"],
            "question": tc["question"],
            "passed": passed,
            "answer": answer,
            "sources": sources
        })
        
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {tc['id']}: {tc['question']}")
        print(f"Answer:\n{answer}\n")
        print(f"Sources: {sources}")
        print("-" * 80)
        
    except Exception as e:
        print(f"[ERROR] {tc['id']}: {e}")
        results.append({
            "id": tc["id"],
            "question": tc["question"],
            "passed": False,
            "error": str(e)
        })

print("\n" + "="*80)
summary_pass = sum(1 for r in results if r.get("passed"))
print(f"Summary: {summary_pass}/{len(results)} tests passed.")

with open('scratch/live_api_test_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2)

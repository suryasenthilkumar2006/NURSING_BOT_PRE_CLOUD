import requests
import json

BASE_URL = "http://127.0.0.1:8000"

test_queries = [
    "What is the eligibility for boys in B.Sc Nursing?",
    "Can a boy study B.Sc Nursing in government colleges in Tamil Nadu?",
    "Can a boy with Arts apply for B.Sc Nursing?"
]

for q in test_queries:
    print(f"\nTesting: '{q}'")
    resp = requests.post(f"{BASE_URL}/api/chat", json={"question": q, "session_id": f"test_{hash(q)}"}, timeout=60)
    if resp.status_code == 200:
        data = resp.json()
        print("Sources:", data.get("sources"))
        print("Answer:\n", data.get("answer"))
    else:
        print("Error:", resp.text)


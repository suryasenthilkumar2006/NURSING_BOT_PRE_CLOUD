import sys
import uuid
import requests
import json

API_URL = "http://127.0.0.1:8000/api/chat"

for q in ["How many years is B.Sc Nursing?", "What are the career opportunities after B.Sc Nursing?", "What is the eligibility for GNM nursing?"]:
    res = requests.post(API_URL, json={"question": q, "session_id": f"dump-{uuid.uuid4()}"}).json()
    print("=" * 60)
    print("QUESTION:", q)
    print("SOURCES:", res.get("sources"))
    print("ANSWER:")
    print(res.get("answer"))
    print()


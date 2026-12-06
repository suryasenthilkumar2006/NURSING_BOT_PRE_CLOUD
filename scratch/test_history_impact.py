import sys
import uuid
import requests
from pathlib import Path

API_URL = "http://127.0.0.1:8000/api/chat"

def test_history_impact():
    print("=" * 70)
    print("TESTING WITH VS WITHOUT CONVERSATION HISTORY")
    print("=" * 70)
    
    questions = [
        "How many years is B.Sc Nursing?",
        "What are the career opportunities after B.Sc Nursing?",
        "What is the eligibility for GNM nursing?"
    ]
    
    # 1. Single shared session (sequential)
    shared_session = f"shared-{uuid.uuid4()}"
    print(f"\n--- RUNNING IN SHARED SESSION: {shared_session} ---")
    shared_results = []
    for q in questions:
        res = requests.post(API_URL, json={"question": q, "session_id": shared_session}).json()
        print(f"\nQ: {q}")
        print(f"Sources: {res.get('sources')}")
        print(f"Rewritten: {res.get('telemetry', {}).get('was_rewritten')}")
        print(f"Answer snippet: {res.get('answer', '')[:200]}...")
        shared_results.append(res)
        
    # 2. Isolated individual sessions (clean, no history)
    print(f"\n--- RUNNING IN ISOLATED SESSIONS (NO HISTORY) ---")
    isolated_results = []
    for q in questions:
        iso_session = f"iso-{uuid.uuid4()}"
        res = requests.post(API_URL, json={"question": q, "session_id": iso_session}).json()
        print(f"\nQ: {q} (Session: {iso_session})")
        print(f"Sources: {res.get('sources')}")
        print(f"Rewritten: {res.get('telemetry', {}).get('was_rewritten')}")
        print(f"Answer snippet: {res.get('answer', '')[:200]}...")
        isolated_results.append(res)

if __name__ == "__main__":
    test_history_impact()


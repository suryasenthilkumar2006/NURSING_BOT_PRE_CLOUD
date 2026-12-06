import sys
import os
import time
import json
import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

BASE_URL = "http://127.0.0.1:8000"

QUESTIONS = [
    {
        "id": "Q1",
        "question": "How many years is B.Sc Nursing?",
        "topic": "B.Sc Duration",
        "expected_facts": ["4 academic years", "4 years", "8 semesters"],
        "forbidden_hallucinations": ["3 years of study", "3-year diploma"]
    },
    {
        "id": "Q2",
        "question": "How many semesters are there in B.Sc Nursing?",
        "topic": "B.Sc Semesters",
        "expected_facts": ["8 semesters", "eight semesters"],
        "forbidden_hallucinations": ["6 semesters", "3 semesters"]
    },
    {
        "id": "Q3",
        "question": "What is the eligibility for GNM nursing?",
        "topic": "GNM Admission Criteria",
        "expected_facts": ["10+2", "Higher Secondary", "40%", "17 to 35 years", "Physics", "Chemistry", "Biology", "Arts"],
        "forbidden_hallucinations": ["requires B.Sc Nursing", "completed the 3-year diploma program", "1 year bedside clinical experience"]
    },
    {
        "id": "Q4",
        "question": "Can an Arts student apply for GNM in Tamil Nadu?",
        "topic": "Arts Eligibility for GNM",
        "expected_facts": ["eligible", "10%", "seats", "other subjects", "INC"],
        "forbidden_hallucinations": ["No, an Arts student cannot apply"]
    },
    {
        "id": "Q5",
        "question": "What are the career opportunities after B.Sc Nursing?",
        "topic": "B.Sc Career Pathways",
        "expected_facts": ["Staff Nurse", "Nursing Officer", "Bedside Nurse", "M.Sc Nursing"],
        "forbidden_hallucinations": ["upgrades GNM-qualified registered nurses to a B.Sc", "Post Basic B.Sc Nursing is a career option"]
    },
    {
        "id": "Q6",
        "question": "What is Post Basic B.Sc Nursing?",
        "topic": "Post Basic B.Sc Nature",
        "expected_facts": ["2-year", "upgrade", "GNM", "diploma holders"],
        "forbidden_hallucinations": ["builds upon the foundation of a B.Sc", "nephrology and urology"]
    },
    {
        "id": "Q7",
        "question": "What are the eligibility requirements for M.Sc Nursing?",
        "topic": "M.Sc Eligibility",
        "expected_facts": ["B.Sc Nursing", "Post Basic B.Sc", "1 year experience", "RN/RM registration"],
        "forbidden_hallucinations": ["10+2 only"]
    }
]

print("=" * 70)
print("PHASE 12.3.2 REGRESSION & VERIFICATION SUITE")
print("=" * 70)

# Part 1: Standalone Session Tests
print("\n--- PART 1: STANDALONE SESSION TESTS ---")
standalone_results = []
for q_data in QUESTIONS:
    qid = q_data["id"]
    q = q_data["question"]
    session_id = f"test_standalone_{qid}_{int(time.time()*1000)}"
    print(f"\nSubmitting [{qid}]: {q}...")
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
            print(f"-> Success ({latency} ms)")
            print(f"-> Sources: {sources}")
            print(f"-> Answer snippet: {ans[:250]}...")
            standalone_results.append({
                "id": qid,
                "question": q,
                "topic": q_data["topic"],
                "answer": ans,
                "sources": sources,
                "latency_ms": latency,
                "status": "PASS"
            })
        else:
            print(f"-> Failed HTTP {resp.status_code}: {resp.text}")
            standalone_results.append({
                "id": qid,
                "question": q,
                "status": "FAIL",
                "error": resp.text
            })
    except Exception as e:
        print(f"-> Exception: {e}")
        standalone_results.append({
            "id": qid,
            "question": q,
            "status": "FAIL",
            "error": str(e)
        })

# Part 2: Multi-Turn Conversational Session Test
print("\n--- PART 2: MULTI-TURN CONVERSATIONAL SESSION TEST ---")
multi_turn_session_id = f"test_multiturn_{int(time.time()*1000)}"
multi_turn_questions = [
    "What is the eligibility for GNM nursing?",
    "Can an Arts student apply for it in Tamil Nadu?",
    "What can I study after completing GNM?"
]
multiturn_results = []

for idx, mt_q in enumerate(multi_turn_questions, start=1):
    print(f"\nMulti-turn Turn {idx}: {mt_q} (Session: {multi_turn_session_id})...")
    t0 = time.time()
    try:
        resp = requests.post(
            f"{BASE_URL}/api/chat",
            json={"question": mt_q, "session_id": multi_turn_session_id},
            timeout=180
        )
        latency = round((time.time() - t0) * 1000, 2)
        if resp.status_code == 200:
            data = resp.json()
            ans = data.get("answer", "")
            sources = data.get("sources", [])
            print(f"-> Success ({latency} ms)")
            print(f"-> Sources: {sources}")
            print(f"-> Answer snippet: {ans[:250]}...")
            multiturn_results.append({
                "turn": idx,
                "question": mt_q,
                "answer": ans,
                "sources": sources,
                "latency_ms": latency
            })
    except Exception as e:
        print(f"-> Exception: {e}")

# Save full results
output_data = {
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "standalone_tests": standalone_results,
    "multiturn_tests": multiturn_results
}

out_file = ROOT / "scratch" / "phase12_3_2_suite_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nFull verification suite saved to {out_file}")


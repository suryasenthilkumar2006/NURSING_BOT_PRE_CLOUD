"""
Unit tests for query_router.py across diverse phrasings, ambiguous queries, and follow-ups.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from query_router import route_nursing_query

test_cases = [
    # 1. Statutory RAG Queries (MUST be RAG_ONLY)
    ("What is the duration of the ANM course in India?", "RAG_ONLY"),
    ("What is the eligibility for GNM nursing?", "RAG_ONLY"),
    ("Can an Arts student apply for B.Sc Nursing?", "RAG_ONLY"),
    ("Can a boy study B.Sc Nursing in India?", "RAG_ONLY"),
    ("What are the career opportunities after B.Sc Nursing?", "RAG_ONLY"),
    ("What is Post Basic B.Sc Nursing?", "RAG_ONLY"),
    ("What specializations are available in M.Sc Nursing?", "RAG_ONLY"),
    ("How many semesters is B.Sc Nursing?", "RAG_ONLY"),
    ("What are the qualifications to become an Assistant Professor in nursing?", "RAG_ONLY"),
    ("What is the renewal procedure for TNNMC registration?", "RAG_ONLY"),

    # 2. Pure Web Intent Queries (MUST be WEB_ONLY)
    ("What is the latest Tamil Nadu B.Sc Nursing counselling schedule?", "WEB_ONLY"),
    ("When is the last date to apply for Tamil Nadu nursing admissions 2026?", "WEB_ONLY"),
    ("Has the merit list for GNM 2026 been released?", "WEB_ONLY"),
    ("Current nursing recruitment notification 2026", "WEB_ONLY"),
    ("What is the AIIMS NORCET 2026 exam date?", "WEB_ONLY"),
    ("When does round 2 seat allotment begin for TN medical selection?", "WEB_ONLY"),
    ("What is the start date for B.Sc Nursing counselling in Tamil Nadu?", "WEB_ONLY"),

    # 3. Hybrid Queries (MUST be BOTH)
    ("What is the eligibility for B.Sc Nursing and what is the last date to apply this year?", "BOTH"),
    ("Tell me GNM course duration and the current counselling schedule", "BOTH"),
    ("What are the requirements for Post Basic B.Sc and when does registration close?", "BOTH"),

    # 4. Ambiguous & Phrasing Variation Safeguards (Must NOT accidentally be WEB_ONLY)
    ("What is the latest eligibility for B.Sc Nursing?", "BOTH"), # Has 'latest' + 'eligibility' -> BOTH or RAG, NEVER WEB_ONLY
    ("Can boys apply for nursing in the current year?", "BOTH"), # Has 'boys' + 'current' -> BOTH, NEVER WEB_ONLY
    ("Is there any new qualification rule for ANM?", "RAG_ONLY"), # Has 'rule' + 'qualification' -> RAG_ONLY
    ("What are current career opportunities for nurses?", "RAG_ONLY"), # Core career question
]

def run_tests():
    passed = 0
    failed = 0
    print(f"{'QUERY':<60} | {'EXPECTED':<10} | {'ACTUAL':<10} | STATUS")
    print("-" * 95)

    for query, expected in test_cases:
        res = route_nursing_query(query)
        actual = res["mode"]
        status = "PASS" if actual == expected else "FAIL"
        if status == "PASS":
            passed += 1
        else:
            failed += 1
        print(f"{query[:58]:<60} | {expected:<10} | {actual:<10} | {status}")
        if status == "FAIL":
            print(f"   Reason: {res['reason']}")

    print("-" * 95)
    print(f"Total: {len(test_cases)} | Passed: {passed} | Failed: {failed}")
    assert failed == 0, f"{failed} test cases failed!"

if __name__ == "__main__":
    run_tests()


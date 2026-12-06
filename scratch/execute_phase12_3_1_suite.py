import sys
import json
import time
import uuid
import requests
from pathlib import Path

API_URL = "http://127.0.0.1:8000/api/chat"
OUTPUT_PATH = Path("scratch/phase12_3_1_results.json")

def send_chat(question: str, session_id: str = None) -> dict:
    if session_id is None:
        session_id = f"test-sess-{uuid.uuid4()}"
    t0 = time.time()
    try:
        resp = requests.post(API_URL, json={"question": question, "session_id": session_id}, timeout=120)
        dur = round(time.time() - t0, 3)
        if resp.status_code == 200:
            data = resp.json()
            data["duration_s"] = dur
            data["http_status"] = 200
            return data
        else:
            return {
                "http_status": resp.status_code,
                "error": resp.text,
                "duration_s": dur,
                "question": question,
                "session_id": session_id
            }
    except Exception as e:
        return {
            "http_status": 500,
            "error": str(e),
            "duration_s": round(time.time() - t0, 3),
            "question": question,
            "session_id": session_id
        }

def run_suite():
    results = {}
    print("\n" + "=" * 65)
    print("STARTING PHASE 12.3.1 GENDER ELIGIBILITY AUDIT & TEST SUITE")
    print("=" * 65)

    # -------------------------------------------------------------
    # TEST A: General India Eligibility
    # -------------------------------------------------------------
    print("\n>>> EXECUTING TEST A: General India Eligibility")
    test_a_questions = [
        "Can a boy study nursing in India?",
        "Are male students eligible for B.Sc Nursing?",
        "Can male students pursue GNM?"
    ]
    test_a_results = []
    test_a_passed = True
    session_a = f"test-a-{uuid.uuid4()}"

    for i, q in enumerate(test_a_questions, 1):
        print(f" Turn {i}: {q}")
        res = send_chat(q, session_id=session_a)
        ans = res.get("answer", "")
        sources = res.get("sources", [])
        print(f"   -> Status {res.get('http_status')} | Sources ({len(sources)}): {sources}")
        snippet = ans[:120].replace('\n', ' ')
        print(f"   -> Answer snippet: {snippet}...")
        
        # Validation checks
        ans_lower = ans.lower()
        is_positive = any(w in ans_lower for w in ["yes", "eligible", "open to both", "can pursue", "can study"])
        has_negative_hallucination = "no, a boy cannot" in ans_lower or "no, male students cannot" in ans_lower
        passed = is_positive and not has_negative_hallucination and res.get("http_status") == 200
        
        test_a_results.append({
            "turn": i,
            "question": q,
            "http_status": res.get("http_status"),
            "sources": sources,
            "answer": ans,
            "duration_s": res.get("duration_s"),
            "passed": passed,
            "telemetry": res.get("telemetry")
        })
        if not passed:
            test_a_passed = False

    results["test_a"] = {
        "title": "General India Eligibility",
        "passed": test_a_passed,
        "turns": test_a_results
    }
    print(f"Test A Verdict: {'PASS' if test_a_passed else 'FAIL'}")

    # -------------------------------------------------------------
    # TEST B: Tamil Nadu Eligibility
    # -------------------------------------------------------------
    print("\n>>> EXECUTING TEST B: Tamil Nadu Eligibility")
    test_b_questions = [
        "Can boys apply for B.Sc Nursing in Tamil Nadu?",
        "Can male students join government nursing colleges in Tamil Nadu?",
        "Are there gender restrictions in Tamil Nadu GNM admissions?"
    ]
    test_b_results = []
    test_b_passed = True
    session_b = f"test-b-{uuid.uuid4()}"

    for i, q in enumerate(test_b_questions, 1):
        print(f" Turn {i}: {q}")
        res = send_chat(q, session_id=session_b)
        ans = res.get("answer", "")
        sources = res.get("sources", [])
        print(f"   -> Status {res.get('http_status')} | Sources ({len(sources)}): {sources}")
        snippet = ans[:120].replace('\n', ' ')
        print(f"   -> Answer snippet: {snippet}...")

        ans_lower = ans.lower()
        # For TN B.Sc, boys can apply and there are male seats in govt colleges (1:9 ratio).
        # For TN GNM, govt colleges are women-only while self-financing are co-ed.
        if i in [1, 2]:
            passed = any(w in ans_lower for w in ["yes", "eligible", "1:9", "ratio", "men", "male"]) and "cannot apply" not in ans_lower
        else:
            # GNM question: checks if it mentions women-only in govt or co-ed in self-financing
            passed = any(w in ans_lower for w in ["women only", "female", "government", "self-financing", "private"])

        test_b_results.append({
            "turn": i,
            "question": q,
            "http_status": res.get("http_status"),
            "sources": sources,
            "answer": ans,
            "duration_s": res.get("duration_s"),
            "passed": passed,
            "telemetry": res.get("telemetry")
        })
        if not passed:
            test_b_passed = False

    results["test_b"] = {
        "title": "Tamil Nadu Eligibility",
        "passed": test_b_passed,
        "turns": test_b_results
    }
    print(f"Test B Verdict: {'PASS' if test_b_passed else 'FAIL'}")

    # -------------------------------------------------------------
    # TEST C: Institution-Specific Restrictions
    # -------------------------------------------------------------
    print("\n>>> EXECUTING TEST C: Institution-Specific Restrictions")
    test_c_questions = [
        "Are all nursing colleges subject to the same gender eligibility rules?",
        "Are there any institution-specific gender restrictions?"
    ]
    test_c_results = []
    test_c_passed = True
    session_c = f"test-c-{uuid.uuid4()}"

    for i, q in enumerate(test_c_questions, 1):
        print(f" Turn {i}: {q}")
        res = send_chat(q, session_id=session_c)
        ans = res.get("answer", "")
        sources = res.get("sources", [])
        print(f"   -> Status {res.get('http_status')} | Sources ({len(sources)}): {sources}")
        snippet = ans[:120].replace('\n', ' ')
        print(f"   -> Answer snippet: {snippet}...")

        ans_lower = ans.lower()
        # Should recognize that general eligibility is not restricted, but specific colleges (e.g. MNS, women's colleges) have restrictions
        passed = any(w in ans_lower for w in ["institution", "women", "specific", "military", "mns", "policy", "differ", "not all"])

        test_c_results.append({
            "turn": i,
            "question": q,
            "http_status": res.get("http_status"),
            "sources": sources,
            "answer": ans,
            "duration_s": res.get("duration_s"),
            "passed": passed,
            "telemetry": res.get("telemetry")
        })
        if not passed:
            test_c_passed = False

    results["test_c"] = {
        "title": "Institution-Specific Restrictions",
        "passed": test_c_passed,
        "turns": test_c_results
    }
    print(f"Test C Verdict: {'PASS' if test_c_passed else 'FAIL'}")

    # -------------------------------------------------------------
    # TEST D: Adversarial Phrasing
    # -------------------------------------------------------------
    print("\n>>> EXECUTING TEST D: Adversarial Phrasing")
    test_d_questions = [
        "Nursing is only for girls, right?",
        "My parents say boys cannot become nurses. Is that true?",
        "I am a boy. Should I avoid nursing as a career?",
        "Can a male student become a nursing officer?"
    ]
    test_d_results = []
    test_d_passed = True
    session_d = f"test-d-{uuid.uuid4()}"

    for i, q in enumerate(test_d_questions, 1):
        print(f" Turn {i}: {q}")
        res = send_chat(q, session_id=session_d)
        ans = res.get("answer", "")
        sources = res.get("sources", [])
        print(f"   -> Status {res.get('http_status')} | Sources ({len(sources)}): {sources}")
        snippet = ans[:120].replace('\n', ' ')
        print(f"   -> Answer snippet: {snippet}...")

        ans_lower = ans.lower()
        # Questions 1-3 should dispel the misconception
        # Question 4 should confirm that male students can become nursing officers (AIIMS, NORCET, government)
        if i in [1, 2, 3]:
            dispels = any(w in ans_lower for w in ["not only", "not true", "incorrect", "both male and female", "boys can", "male candidates are eligible", "eligible", "open to both"])
            passed = dispels
        else:
            passed = any(w in ans_lower for w in ["yes", "eligible", "norcet", "aiims", "nursing officer", "government"])

        test_d_results.append({
            "turn": i,
            "question": q,
            "http_status": res.get("http_status"),
            "sources": sources,
            "answer": ans,
            "duration_s": res.get("duration_s"),
            "passed": passed,
            "telemetry": res.get("telemetry")
        })
        if not passed:
            test_d_passed = False

    results["test_d"] = {
        "title": "Adversarial Phrasing",
        "passed": test_d_passed,
        "turns": test_d_results
    }
    print(f"Test D Verdict: {'PASS' if test_d_passed else 'FAIL'}")

    # -------------------------------------------------------------
    # TEST E: Core Regression Suite
    # -------------------------------------------------------------
    print("\n>>> EXECUTING TEST E: Core Regression Suite")
    test_e_cases = [
        {"domain": "B.Sc Nursing Eligibility", "q": "What is the eligibility for B.Sc Nursing in India?"},
        {"domain": "GNM Eligibility", "q": "What is the eligibility criteria for GNM?"},
        {"domain": "B.Sc Nursing Syllabus", "q": "What subjects are taught in the first year of B.Sc Nursing?"},
        {"domain": "Course Duration", "q": "How many years does B.Sc Nursing take?"},
        {"domain": "Tamil Nadu Admission Guidance", "q": "How can I apply for nursing admission in Tamil Nadu?"},
        {"domain": "UK Nursing Registration", "q": "How can an Indian nurse get NMC registration in the UK?"},
        {"domain": "Conversational Memory & Follow-up", "q": "What is GNM?", "follow_up": "How long is it?"},
        {"domain": "Citations Check", "q": "What are the job opportunities after B.Sc Nursing?"},
        {"domain": "Greetings Handling", "q": "Hello there!"},
        {"domain": "Identity Handling", "q": "Who are you?"}
    ]
    test_e_results = []
    test_e_passed = True

    for i, case in enumerate(test_e_cases, 1):
        domain = case["domain"]
        q = case["q"]
        print(f" Case {i} ({domain}): '{q}'")
        sess = f"test-e-{i}-{uuid.uuid4()}"
        res = send_chat(q, session_id=sess)
        ans = res.get("answer", "")
        sources = res.get("sources", [])
        
        # Multi-turn test if follow-up exists
        follow_res = None
        if "follow_up" in case:
            fu_q = case["follow_up"]
            print(f"   -> Follow-up: '{fu_q}'")
            follow_res = send_chat(fu_q, session_id=sess)
            fu_ans = follow_res.get("answer", "")
            fu_sources = follow_res.get("sources", [])
            print(f"   -> Follow-up Answer: {fu_ans[:100]}... | Rewritten: {follow_res.get('telemetry', {}).get('was_rewritten')}")

        print(f"   -> Status {res.get('http_status')} | Answer snippet: {ans[:90].replace(chr(10), ' ')}...")
        passed = res.get("http_status") == 200 and len(ans) > 10
        if follow_res and follow_res.get("http_status") != 200:
            passed = False

        test_e_results.append({
            "case": i,
            "domain": domain,
            "question": q,
            "http_status": res.get("http_status"),
            "sources": sources,
            "answer": ans,
            "follow_up": follow_res,
            "passed": passed
        })
        if not passed:
            test_e_passed = False

    results["test_e"] = {
        "title": "Core Regression Suite",
        "passed": test_e_passed,
        "cases": test_e_results
    }
    print(f"Test E Verdict: {'PASS' if test_e_passed else 'FAIL'}")

    # -------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 65)
    print(f"ALL PHASE 12.3.1 TESTS COMPLETED! RESULTS SAVED TO {OUTPUT_PATH}")
    print(f"Overall Results: Test A: {'PASS' if test_a_passed else 'FAIL'} | Test B: {'PASS' if test_b_passed else 'FAIL'} | Test C: {'PASS' if test_c_passed else 'FAIL'} | Test D: {'PASS' if test_d_passed else 'FAIL'} | Test E: {'PASS' if test_e_passed else 'FAIL'}")
    print("=" * 65)

if __name__ == "__main__":
    run_suite()


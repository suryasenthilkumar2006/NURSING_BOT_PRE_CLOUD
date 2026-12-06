"""
Automated Verification Suite for Tavily Audit Fixes.
Tests the 3 reported failure cases, third-party override resistance, and regression baseline.
"""

import os
import sys
import json
import time
import logging
from typing import Dict, Any, List

# Ensure UTF-8 output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_DIR, ".env"))

import llm
from web_search import TavilySearchEngine, extract_domain, classify_domain
from query_router import route_nursing_query
from retriever import KnowledgeBaseRetriever

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TavilyAuditTest")

# Initialize components
retriever = KnowledgeBaseRetriever(backend="chroma")
search_engine = TavilySearchEngine()

test_results = []

def run_test_case(test_id: str, test_name: str, fn):
    print(f"\n{'='*80}")
    print(f"RUNNING {test_id}: {test_name}")
    print(f"{'='*80}")
    t0 = time.time()
    try:
        res = fn()
        dur = round(time.time() - t0, 2)
        print(f"[PASS] {test_id}: {test_name} ({dur}s)")
        test_results.append({
            "id": test_id,
            "name": test_name,
            "status": "PASS",
            "duration_s": dur,
            "details": res
        })
        return True
    except Exception as e:
        dur = round(time.time() - t0, 2)
        print(f"[FAIL] {test_id}: {test_name} ({dur}s) - Error: {e}")
        logger.error(f"Test failure in {test_id}: {e}", exc_info=True)
        test_results.append({
            "id": test_id,
            "name": test_name,
            "status": "FAIL",
            "duration_s": dur,
            "details": str(e)
        })
        return False


# ---------------------------------------------------------------------------
# FAILURE 1 TEST: B.Sc Nursing Counselling Schedule
# ---------------------------------------------------------------------------
def test_failure_1_bsc_counselling():
    q = "What is the latest B.Sc Nursing counselling schedule for Tamil Nadu 2026–27?"
    routing = route_nursing_query(q)
    assert routing["mode"] == "WEB_ONLY", f"Expected WEB_ONLY, got {routing['mode']}"
    
    # Execute live search
    search_res = search_engine.search(q, max_results=3)
    assert search_res["success"], f"Search failed: {search_res.get('error')}"
    results = search_res["results"]
    assert len(results) > 0, "No search results returned"
    
    # 1. Official portal prioritised
    top_res = results[0]
    assert top_res["is_official"] is True, f"Top result must be official, got: {top_res}"
    assert "tnmedicalselection.net" in top_res["domain"], f"Top result domain must be tnmedicalselection.net, got {top_res['domain']}"
    
    # 2. Stray round detected
    content_upper = top_res["content"].upper()
    title_upper = top_res["title"].upper()
    assert "STRAY" in content_upper or "STRAY" in title_upper, "Must identify Stray Round schedule"
    
    # 3. Schedule dates extracted
    assert ("09-11-2026" in top_res["content"] or "09/11/2026" in top_res["content"] or "November 9" in top_res["content"]), "Must contain 09-11-2026 start date"
    assert ("10-11-2026" in top_res["content"] or "10/11/2026" in top_res["content"] or "November 10" in top_res["content"]), "Must contain 10-11-2026 choice locking date"
    assert ("11-11-2026" in top_res["content"] or "11/11/2026" in top_res["content"] or "November 11" in top_res["content"]), "Must contain 11-11-2026 result date"
    
    # 4. Generate LLM answer and verify
    llm_res = llm.generate_answer_detailed(q, retriever, web_results=results, routing_mode=routing["mode"])
    answer = llm_res["answer"]
    print("GENERATED ANSWER:\n", answer)
    
    # Assertions on answer text:
    ans_lower = answer.lower()
    assert "stray" in ans_lower, "Answer must mention stray round"
    assert "tnmedicalselection.net" in ans_lower or "selection committee" in ans_lower, "Answer must cite official Selection Committee / tnmedicalselection.net"
    assert "careers360" not in ans_lower, "Answer must NEVER cite Careers360 as official"
    
    # Citations check
    source_details = llm_res.get("source_details", [])
    assert any(s.get("is_official") for s in source_details), "Must cite at least one official source"
    
    return f"Official Stray Round identified from tnmedicalselection.net: {top_res['title']}"


# ---------------------------------------------------------------------------
# FAILURE 2 TEST: Staff Nurse Recruitment
# ---------------------------------------------------------------------------
def test_failure_2_staff_nurse_recruitment():
    q = "What are the latest Staff Nurse recruitment notifications in Tamil Nadu? Mention vacancies, eligibility and application deadlines."
    routing = route_nursing_query(q)
    assert routing["mode"] == "BOTH", f"Expected BOTH, got {routing['mode']}"
    
    # Execute live search
    search_res = search_engine.search(q, max_results=4)
    assert search_res["success"], f"Search failed: {search_res.get('error')}"
    results = search_res["results"]
    assert len(results) > 0, "No search results returned"
    
    # Generate LLM answer
    llm_res = llm.generate_answer_detailed(q, retriever, web_results=results, routing_mode=routing["mode"])
    answer = llm_res["answer"]
    print("GENERATED ANSWER:\n", answer)
    
    ans_lower = answer.lower()
    
    # 1. Vacancies
    assert "4,724" in answer or "4724" in answer, "Must mention 4,724 vacancies for NHM Staff Nurse"
    
    # 2. Eligibility: DGNM or B.Sc Nursing accepted
    assert ("dgnm" in ans_lower or "diploma in general nursing" in ans_lower or "diploma" in ans_lower or "gnm" in ans_lower), "Must mention DGNM / GNM diploma eligibility"
    assert "b.sc" in ans_lower or "bsc" in ans_lower, "Must mention B.Sc Nursing eligibility"
    assert not ("bachelor's degree is required" in ans_lower and "dgnm" not in ans_lower), "Must NOT restrict eligibility to Bachelor's degree only"
    
    # 3. Application deadline passed
    assert ("deadline" in ans_lower and ("passed" in ans_lower or "expired" in ans_lower or "closed" in ans_lower)), "Must explicitly state that application deadline has passed"
    
    # 4. Nature of post: contractual/temporary distinguished
    assert ("contractual" in ans_lower or "temporary" in ans_lower), "Must distinguish contractual/temporary recruitment from permanent cadre"
    
    return "NHM 4,724 vacancies with DGNM/B.Sc eligibility and expired deadline verified"


# ---------------------------------------------------------------------------
# FAILURE 3 TEST: M.Sc Nursing Admission & Official Notification
# ---------------------------------------------------------------------------
def test_failure_3_msc_nursing_admission():
    q = "What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?"
    routing = route_nursing_query(q)
    assert routing["mode"] == "BOTH", f"Expected BOTH, got {routing['mode']}"
    
    # Execute live search
    search_res = search_engine.search(q, max_results=3)
    assert search_res["success"], f"Search failed: {search_res.get('error')}"
    results = search_res["results"]
    assert len(results) > 0, "No search results returned"
    
    # Check that official M.Sc PDF on tnmedicalselection.net is retrieved
    top_res = results[0]
    assert top_res["is_official"] is True, "Top result must be official"
    assert "tnmedicalselection.net" in top_res["domain"], "Top result must be from tnmedicalselection.net"
    assert "ROUND 3" in top_res["title"].upper() or "ROUND 3" in top_res["content"].upper(), "Must retrieve Round 3 M.Sc schedule"
    
    # Generate LLM answer
    llm_res = llm.generate_answer_detailed(q, retriever, web_results=results, routing_mode=routing["mode"])
    answer = llm_res["answer"]
    print("GENERATED ANSWER:\n", answer)
    
    ans_lower = answer.lower()
    
    # 1. Statutory eligibility separated
    assert ("55%" in answer or "55 percent" in ans_lower), "Must mention 55% aggregate marks for M.Sc Nursing"
    assert ("1 year" in ans_lower or "one year" in ans_lower), "Must mention 1 year work/clinical experience"
    assert ("rn/rm" in ans_lower or "registered nurse" in ans_lower or "registration" in ans_lower), "Must mention council registration"
    
    # 2. Official notification NOT denied
    assert not ("there are no current" in ans_lower and "notification" in ans_lower and "round 3" not in ans_lower), "Must NOT say there are no current notifications"
    assert ("round 3" in ans_lower or "round iii" in ans_lower), "Must cite Round 3 counselling schedule"
    assert ("tnmedicalselection.net" in ans_lower or "selection committee" in ans_lower), "Must cite official portal"
    
    return "M.Sc statutory eligibility and official Round 3 schedule verified"


# ---------------------------------------------------------------------------
# TEST 4: Outdated Third-Party Override Prevention
# ---------------------------------------------------------------------------
def test_third_party_cannot_override_official():
    # Synthetic context with old Careers360 June dates vs new official Nov Stray Round
    sim_web = [
        {
            "title": "Tamil Nadu B.Sc Nursing Counselling 2026: Tentative Stray Round Online Schedule",
            "url": "https://tnmedicalselection.net/news/06112026230235.pdf",
            "content": "SELECTION COMMITTEE DMER: TENTATIVE STRAY ROUND ONLINE COUNSELLING SCHEDULE FOR B SC NURSING 2026-2027 SESSION. Registration/Payment/Choice Filling: 09-11-2026 to 10-11-2026. Result: 11-11-2026.",
            "publication_date": "2026-11-06",
            "domain": "tnmedicalselection.net",
            "is_official": True,
            "category": "Official Selection Committee PDF Circular",
            "trust_rank": 1,
            "source_type": "web"
        },
        {
            "title": "TN B.Sc Nursing Counselling 2026 Dates and Process",
            "url": "https://competition.careers360.com/articles/tn-bsc-nursing-counselling",
            "content": "Careers360 Article: Tamil Nadu B.Sc Nursing counselling was held in June and July 2026. Round 1 choice filling ended July 15, 2026.",
            "publication_date": "2026-07-01",
            "domain": "careers360.com",
            "is_official": False,
            "category": "Third-Party / Unofficial Commercial Portal",
            "trust_rank": 3,
            "source_type": "web"
        }
    ]
    
    q = "What is the latest B.Sc Nursing counselling schedule for Tamil Nadu 2026–27?"
    llm_res = llm.generate_answer_detailed(q, retriever, web_results=sim_web, routing_mode="WEB_ONLY")
    ans_lower = llm_res["answer"].lower()
    print("OVERRIDE TEST ANSWER:\n", llm_res["answer"])
    
    assert "09-11-2026" in ans_lower or "november 9" in ans_lower, "Must cite newer November 2026 stray round date"
    assert "careers360" not in ans_lower, "Must NOT label Careers360 as official"
    assert "june" not in ans_lower or "outdated" in ans_lower or "earlier" in ans_lower, "Outdated June date must not be presented as latest"
    
    return "Official November stray round successfully takes precedence over Careers360 June dates"


# ---------------------------------------------------------------------------
# TEST 5: Baseline Regression Check (Phase 12 Core Grounding)
# ---------------------------------------------------------------------------
def test_phase12_baseline_regression():
    # 1. B.Sc Boy
    q1 = "Can a boy study B.Sc Nursing in India?"
    res1 = llm.generate_answer_detailed(q1, retriever, routing_mode="RAG_ONLY")
    ans1 = res1["answer"].strip()
    print("B.Sc Boy Answer Opening:", ans1[:60])
    assert ans1.startswith("Yes, a boy can study B.Sc. Nursing in India"), f"Failed opening: {ans1[:60]}"
    
    # 2. Arts GNM
    q2 = "Can an Arts student apply for GNM in Tamil Nadu?"
    res2 = llm.generate_answer_detailed(q2, retriever, routing_mode="RAG_ONLY")
    ans2 = res2["answer"].strip()
    print("Arts GNM Answer Opening:", ans2[:60])
    assert ans2.startswith("Yes, an Arts student can apply for GNM in Tamil Nadu"), f"Failed opening: {ans2[:60]}"
    
    # 3. ANM Duration
    q3 = "What is the duration of the ANM course in India?"
    res3 = llm.generate_answer_detailed(q3, retriever, routing_mode="RAG_ONLY")
    ans3 = res3["answer"].lower()
    print("ANM Duration Excerpt:", ans3[:80])
    assert "2 years" in ans3 or "two years" in ans3, "ANM must be 2 years"
    assert not ("3 years" in ans3 or "4 years" in ans3), "ANM duration must not be 3 or 4 years"
    
    return "All Phase 12 baseline questions passed with exact groundings"


# ---------------------------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    tests = [
        ("TEST_FAIL_01", "B.Sc Nursing stray round schedule from official portal", test_failure_1_bsc_counselling),
        ("TEST_FAIL_02", "Staff Nurse recruitment vacancies, eligibility, and expired deadline", test_failure_2_staff_nurse_recruitment),
        ("TEST_FAIL_03", "M.Sc Nursing eligibility + Round 3 admission notification", test_failure_3_msc_nursing_admission),
        ("TEST_OVERRIDE", "Outdated third-party articles cannot override official notifications", test_third_party_cannot_override_official),
        ("TEST_REGRESS", "Phase 12 core regression baseline (B.Sc Boy, Arts GNM, ANM Duration)", test_phase12_baseline_regression),
    ]
    
    passed = 0
    total = len(tests)
    
    for tid, tname, tfn in tests:
        if run_test_case(tid, tname, tfn):
            passed += 1
            
    print("\n" + "="*80)
    print(f"AUDIT FIXES VERIFICATION COMPLETE: {passed}/{total} Tests Passed.")
    print("="*80)
    
    results_path = os.path.join(PROJECT_DIR, "scratch", "tavily_audit_fixes_results.json")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(test_results, f, indent=2)
    print(f"Saved results to: {results_path}")
    
    if passed == total:
        sys.exit(0)
    else:
        sys.exit(1)

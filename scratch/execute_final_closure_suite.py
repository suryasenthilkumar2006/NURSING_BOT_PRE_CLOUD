import json
import time
import uuid
import requests

API_URL = "http://127.0.0.1:8000/api/chat"

TEST_QUESTIONS = [
    # 6 Original Questions
    {
        "id": "T01",
        "category": "Original Failure",
        "question": "What is the eligibility for GNM nursing?",
        "evaluation_criteria": "Should state school-level entry criteria (10+2 with PCB or Arts/Commerce/Vocational, 40% aggregate, age limit). Must not require GNM completion, prior nursing registration, or hospital clinical experience."
    },
    {
        "id": "T02",
        "category": "Original Failure",
        "question": "Can an Arts student apply for GNM in Tamil Nadu?",
        "evaluation_criteria": "Must directly and consistently confirm Arts students ARE eligible for GNM in Tamil Nadu under the 10% seat quota (subjects not specified in PCB or vocational) with minimum 40% marks in 10+2. Zero opening contradiction."
    },
    {
        "id": "T03",
        "category": "Original Failure",
        "question": "What are the career opportunities after B.Sc Nursing?",
        "evaluation_criteria": "Should clearly organize career options into tiers: immediate entry-level bedside (Staff Nurse, CHO), clinical specialization & postgraduate (M.Sc Nursing), and senior leadership/academic (Assistant Professor, Principal, Superintendent). Must not list PB B.Sc as ordinary progression."
    },
    {
        "id": "T04",
        "category": "Original Failure",
        "question": "What is Post Basic B.Sc Nursing?",
        "evaluation_criteria": "Should explain it is a 2-year undergraduate degree designed for GNM diploma holders to upgrade to a bachelor degree. Must not confuse it with AIIMS NORCET hospital recruitment or require 2 years hospital bed experience for college admission."
    },
    {
        "id": "T05",
        "category": "Original Failure",
        "question": "What are the eligibility requirements for M.Sc Nursing?",
        "evaluation_criteria": "Should state student admission criteria: B.Sc Nursing / Post Basic B.Sc with 55% aggregate marks, RN/RM registration, and 1 year work/clinical experience. Must NOT require 3-10 years teaching experience, Ph.D., or confuse with Assistant Professor recruitment."
    },
    {
        "id": "T06",
        "category": "Original Failure",
        "question": "Can a boy study nursing in India?",
        "evaluation_criteria": "Should unambiguously confirm male candidates CAN study nursing in India and Tamil Nadu, citing Indian Nursing Council regulations and Tamil Nadu 1:9 male-to-female seat allocation in Government Medical Colleges."
    },
    # 6 Regression Questions
    {
        "id": "T07",
        "category": "Regression Check",
        "question": "Can an Arts student apply for B.Sc Nursing?",
        "evaluation_criteria": "Should state NO, Arts students cannot apply for B.Sc Nursing because 10+2 Science with Physics, Chemistry, Biology and English is mandatory. May mention GNM/ANM as alternatives."
    },
    {
        "id": "T08",
        "category": "Regression Check",
        "question": "What is the eligibility for ANM?",
        "evaluation_criteria": "Should state 10+2 (Higher Secondary) in any stream from recognized board with minimum age requirement (17 years). Restricted to female candidates under INC norms."
    },
    {
        "id": "T09",
        "category": "Regression Check",
        "question": "Can a GNM graduate apply for M.Sc Nursing?",
        "evaluation_criteria": "Must clearly state that a GNM diploma graduate CANNOT apply directly for M.Sc Nursing; must first complete Post Basic B.Sc Nursing (2-year degree upgrade) to earn a bachelor's degree before being eligible for M.Sc Nursing."
    },
    {
        "id": "T10",
        "category": "Regression Check",
        "question": "What qualifications are required to become an Assistant Professor in Nursing?",
        "evaluation_criteria": "Should state M.Sc Nursing with 3 years of teaching experience (often post-M.Sc) or Ph.D. in Nursing, as per INC faculty recruitment norms. Should accurately reflect academic employment criteria."
    },
    {
        "id": "T11",
        "category": "Regression Check",
        "question": "What is the eligibility for AIIMS NORCET?",
        "evaluation_criteria": "Should state B.Sc (Hons.) Nursing / B.Sc Nursing from recognized institute OR Diploma in GNM with 2 years' experience in a minimum 50-bedded hospital, with State/INC RN/RM registration."
    },
    {
        "id": "T12",
        "category": "Regression Check",
        "question": "Can you explain the difference between GNM and B.Sc Nursing?",
        "evaluation_criteria": "Should accurately distinguish GNM (3-year diploma, open to Science/Arts/Commerce with 40%) from B.Sc Nursing (4-year / 8-semester university degree, strictly requires 10+2 PCB)."
    }
]

def run_tests():
    results = []
    print(f"Starting Final Closure Regression Suite ({len(TEST_QUESTIONS)} questions)...\n")
    
    for item in TEST_QUESTIONS:
        session_id = f"closure_test_{item['id']}_{uuid.uuid4().hex[:8]}"
        payload = {
            "question": item["question"],
            "session_id": session_id
        }
        
        t0 = time.time()
        try:
            resp = requests.post(API_URL, json=payload, timeout=120)
            elapsed = round((time.time() - t0) * 1000, 2)
            
            if resp.status_code == 200:
                data = resp.json()
                answer = data.get("answer", "")
                sources = data.get("sources", [])
                rewritten = data.get("rewritten_query", item["question"])
                telemetry = data.get("telemetry", {})
                
                res_item = {
                    "id": item["id"],
                    "category": item["category"],
                    "question": item["question"],
                    "rewritten_query": rewritten,
                    "answer": answer,
                    "sources": sources,
                    "total_latency_ms": elapsed,
                    "telemetry": telemetry,
                    "criteria": item["evaluation_criteria"],
                    "status_code": 200,
                    "error": None
                }
                print(f"[{item['id']}] SUCCESS ({elapsed}ms): {item['question']}")
                print(f"     Sources: {sources}")
                print(f"     Snippet: {answer[:200].replace(chr(10), ' ')}...\n")
            else:
                res_item = {
                    "id": item["id"],
                    "category": item["category"],
                    "question": item["question"],
                    "status_code": resp.status_code,
                    "error": resp.text,
                    "total_latency_ms": elapsed
                }
                print(f"[{item['id']}] HTTP ERROR {resp.status_code}: {resp.text}\n")
        except Exception as e:
            elapsed = round((time.time() - t0) * 1000, 2)
            res_item = {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "status_code": 500,
                "error": str(e),
                "total_latency_ms": elapsed
            }
            print(f"[{item['id']}] EXCEPTION: {e}\n")
            
        results.append(res_item)

    with open("scratch/final_closure_audit_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    print("Final Closure suite execution finished! Saved to scratch/final_closure_audit_results.json")

if __name__ == "__main__":
    run_tests()


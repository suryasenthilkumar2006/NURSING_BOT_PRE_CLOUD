import requests
import json
import time
import uuid

API_URL = "http://127.0.0.1:8000/api/chat"

test_cases = [
    # --- ANM ---
    {
        "id": "ANM_01",
        "programme": "ANM",
        "category": "Admission Eligibility",
        "question": "What is the eligibility for ANM nursing?"
    },
    {
        "id": "ANM_02",
        "programme": "ANM",
        "category": "Gender Restriction",
        "question": "Can a male student study ANM in India?"
    },
    {
        "id": "ANM_03",
        "programme": "ANM",
        "category": "Programme Duration",
        "question": "What is the duration of the ANM course in India?"
    },

    # --- GNM ---
    {
        "id": "GNM_01",
        "programme": "GNM",
        "category": "Admission Eligibility",
        "question": "What is the admission eligibility for GNM nursing?"
    },
    {
        "id": "GNM_02",
        "programme": "GNM",
        "category": "Stream / Arts Quota",
        "question": "Can an Arts student apply for GNM in Tamil Nadu?"
    },
    {
        "id": "GNM_03",
        "programme": "GNM",
        "category": "Gender Inclusion",
        "question": "Can boys apply for GNM in Tamil Nadu?"
    },
    {
        "id": "GNM_04",
        "programme": "GNM",
        "category": "Programme Duration",
        "question": "What is the duration of the GNM course?"
    },

    # --- B.Sc Nursing ---
    {
        "id": "BSC_01",
        "programme": "B.Sc Nursing",
        "category": "Admission Eligibility",
        "question": "What is the eligibility to join B.Sc Nursing in India?"
    },
    {
        "id": "BSC_02",
        "programme": "B.Sc Nursing",
        "category": "Stream Exclusion",
        "question": "Can an Arts student apply for B.Sc Nursing?"
    },
    {
        "id": "BSC_03",
        "programme": "B.Sc Nursing",
        "category": "Gender Inclusion",
        "question": "Can a boy study B.Sc Nursing in India?"
    },
    {
        "id": "BSC_04",
        "programme": "B.Sc Nursing",
        "category": "Duration & Curriculum",
        "question": "How many years and semesters is B.Sc Nursing?"
    },
    {
        "id": "BSC_05",
        "programme": "B.Sc Nursing",
        "category": "Career Progression",
        "question": "What are the career opportunities after B.Sc Nursing?"
    },

    # --- Post Basic B.Sc Nursing ---
    {
        "id": "PBBSC_01",
        "programme": "Post Basic B.Sc Nursing",
        "category": "Programme Definition",
        "question": "What is Post Basic B.Sc Nursing?"
    },
    {
        "id": "PBBSC_02",
        "programme": "Post Basic B.Sc Nursing",
        "category": "Admission Eligibility",
        "question": "What is the eligibility for Post Basic B.Sc Nursing?"
    },
    {
        "id": "PBBSC_03",
        "programme": "Post Basic B.Sc Nursing",
        "category": "Programme Duration",
        "question": "What is the duration of Post Basic B.Sc Nursing?"
    },

    # --- M.Sc Nursing ---
    {
        "id": "MSC_01",
        "programme": "M.Sc Nursing",
        "category": "Student Admission Eligibility",
        "question": "What are the eligibility requirements for M.Sc Nursing?"
    },
    {
        "id": "MSC_02",
        "programme": "M.Sc Nursing",
        "category": "Academic Bridge Pathway",
        "question": "Can a GNM graduate apply directly for M.Sc Nursing?"
    },
    {
        "id": "MSC_03",
        "programme": "M.Sc Nursing",
        "category": "Specializations",
        "question": "What specializations are available in M.Sc Nursing?"
    },
    {
        "id": "MSC_04",
        "programme": "M.Sc Nursing",
        "category": "Faculty Recruitment Comparison",
        "question": "What qualifications are required to become an Assistant Professor in Nursing?"
    },

    # --- Numerical Seat Aggregation ---
    {
        "id": "SEAT_01",
        "programme": "Numerical Seat Aggregation",
        "category": "Structured College Vacancy",
        "question": "What is the total combined vacant B.Sc Nursing seats across both Male and Female categories in Madras Medical College for Round 1?"
    },
    {
        "id": "SEAT_02",
        "programme": "Numerical Seat Aggregation",
        "category": "Structured Govt Colleges Total",
        "question": "What is the total number of B.Sc Nursing vacant seats across all Government Medical Colleges in Round 1 for both Male and Female candidates combined?"
    },
    {
        "id": "SEAT_03",
        "programme": "Numerical Seat Aggregation",
        "category": "Unstructured RAG Fallback (GNM Seats)",
        "question": "How many GNM seats are there in Government Colleges in Tamil Nadu?"
    },
    {
        "id": "SEAT_04",
        "programme": "Numerical Seat Aggregation",
        "category": "Unstructured RAG Fallback (M.Sc Seats)",
        "question": "What is the total seat matrix for M.Sc Nursing in Tamil Nadu Government Medical Colleges?"
    }
]

print(f"Beginning Post-Stabilization Audit of {len(test_cases)} Test Cases...\n" + "="*80)
audit_results = []

for idx, tc in enumerate(test_cases, 1):
    session_id = str(uuid.uuid4())
    payload = {
        "question": tc["question"],
        "session_id": session_id
    }
    
    t0 = time.time()
    try:
        resp = requests.post(API_URL, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        latency = round((time.time() - t0) * 1000, 2)
        
        answer = data.get("answer", "")
        sources = data.get("sources", [])
        telemetry = data.get("telemetry", {})
        
        result_item = {
            "id": tc["id"],
            "programme": tc["programme"],
            "category": tc["category"],
            "question": tc["question"],
            "success": data.get("success", False),
            "latency_ms": latency,
            "answer": answer,
            "sources": sources,
            "telemetry": telemetry
        }
        
        print(f"[{idx}/{len(test_cases)}] {tc['id']} ({tc['programme']} - {tc['category']})")
        print(f"Q: {tc['question']}")
        print(f"Latency: {latency}ms | Sources: {sources}")
        print(f"Answer snippet: {answer[:180]}...")
        print("-" * 80)
        
        audit_results.append(result_item)
        
    except Exception as e:
        print(f"[{idx}/{len(test_cases)}] ERROR on {tc['id']}: {e}")
        audit_results.append({
            "id": tc["id"],
            "programme": tc["programme"],
            "category": tc["category"],
            "question": tc["question"],
            "success": False,
            "error": str(e)
        })

with open("scratch/post_stabilization_audit_results.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, indent=2)

print("\n" + "="*80)
print(f"Audit completed: {len(audit_results)} queries processed. Saved to scratch/post_stabilization_audit_results.json")


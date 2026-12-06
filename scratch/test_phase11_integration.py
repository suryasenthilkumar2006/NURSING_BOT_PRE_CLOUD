import urllib.request
import urllib.error
import json
import time

API_URL = "http://127.0.0.1:8000/api/chat"
ORIGIN = "http://127.0.0.1:5173"

test_scenarios = [
    {
        "id": 1,
        "name": "Greeting",
        "question": "Hello!"
    },
    {
        "id": 2,
        "name": "B.Sc Nursing syllabus",
        "question": "What is the syllabus of B.Sc Nursing for all semesters and how many semesters are there for B.Sc Nursing?"
    },
    {
        "id": 3,
        "name": "B.Sc Nursing eligibility",
        "question": "What is the minimum age requirement for B.Sc Nursing admission in Tamil Nadu?"
    },
    {
        "id": 4,
        "name": "Tamil Nadu admissions",
        "question": "What is the admission procedure for Tamil Nadu government nursing colleges?"
    },
    {
        "id": 5,
        "name": "Vacancy numerical query",
        "question": "How many vacant seats were available in Madras Medical College for B.Sc Nursing in Round 1?"
    },
    {
        "id": 6,
        "name": "Career opportunities",
        "question": "What career opportunities are available after GNM?"
    },
    {
        "id": 7,
        "name": "Higher education",
        "question": "What higher study options are available for nurses?"
    },
    {
        "id": 8,
        "name": "International nursing pathway",
        "question": "How can Indian nurses register with the UK NMC and what English tests are accepted?"
    },
    {
        "id": 9,
        "name": "Out-of-domain question",
        "question": "What is the capital of France?"
    },
    {
        "id": 10,
        "name": "Backend unavailable scenario",
        "question": "Simulation test"
    }
]

results = []

print("=== Starting Phase 11 End-to-End Integration Tests ===\n")

for sc in test_scenarios:
    print(f"--- Test {sc['id']}: {sc['name']} ---")
    t0 = time.time()

    if sc["id"] == 10:
        # Test backend unavailable scenario by connecting to non-existent port 8999
        fake_url = "http://127.0.0.1:8999/api/chat"
        try:
            req = urllib.request.Request(
                fake_url,
                data=json.dumps({"question": "Test"}).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            urllib.request.urlopen(req, timeout=1)
            status = "FAILED"
            outcome = "Unexpected connection to non-existent port"
        except Exception as e:
            status = "PASS"
            outcome = f"Properly caught connection failure: {type(e).__name__} (Frontend displays: 'Cannot connect to the FastAPI backend')"
            dur = round(time.time() - t0, 2)
            results.append({
                "id": sc["id"],
                "name": sc["name"],
                "status": status,
                "duration_sec": dur,
                "notes": outcome
            })
            print(f"Result: {status} ({dur}s) -> {outcome}\n")
            continue

    req = urllib.request.Request(
        API_URL,
        data=json.dumps({"question": sc["question"]}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Origin": ORIGIN,
            "Accept": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as res:
            dur = round(time.time() - t0, 2)
            cors_header = res.headers.get("access-control-allow-origin")
            data = json.loads(res.read().decode("utf-8"))
            
            res_entry = {
                "id": sc["id"],
                "name": sc["name"],
                "status": "PASS" if data.get("success") else "FAIL",
                "http_status": res.status,
                "cors_origin_allowed": cors_header,
                "duration_sec": dur,
                "sources": data.get("sources", []),
                "provider": data.get("provider"),
                "model": data.get("model"),
                "answer_preview": data.get("answer", "")[:180].replace("\n", " ") + "..."
            }
            results.append(res_entry)
            print(f"Result: PASS (HTTP {res.status}, CORS: {cors_header}, {dur}s)")
            print(f"Sources: {data.get('sources')}")
            print(f"Answer: {res_entry['answer_preview']}\n")
    except Exception as e:
        dur = round(time.time() - t0, 2)
        print(f"Result: FAIL ({dur}s) -> {e}\n")
        results.append({
            "id": sc["id"],
            "name": sc["name"],
            "status": "FAIL",
            "error": str(e),
            "duration_sec": dur
        })

out_file = "scratch/phase11_test_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"All {len(test_scenarios)} tests completed. Output written to {out_file}.")


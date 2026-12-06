import os
import sys
from pathlib import Path
import json
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(str(PROJECT_ROOT))

from retriever import KnowledgeBaseRetriever
from llm import generate_answer_detailed

print("Initializing retriever...")
retriever = KnowledgeBaseRetriever(backend="postgres")
print("Retriever initialized successfully.")

test_cases = [
    {
        "id": 1,
        "name": "B.Sc Nursing semester-wise syllabus",
        "question": "What is the syllabus of B.Sc Nursing for all semesters and how many semesters are there for B.Sc Nursing?"
    },
    {
        "id": 2,
        "name": "M.Sc Nursing query",
        "question": "What is the eligibility and duration for M.Sc Nursing in Tamil Nadu?"
    },
    {
        "id": 3,
        "name": "B.Sc Nursing eligibility",
        "question": "What is the minimum age requirement for B.Sc Nursing admission in Tamil Nadu?"
    },
    {
        "id": 4,
        "name": "Tamil Nadu admission",
        "question": "What is the admission procedure for Tamil Nadu government nursing colleges?"
    },
    {
        "id": 5,
        "name": "Numerical vacancy query",
        "question": "How many vacant seats were available in Madras Medical College for B.Sc Nursing in Round 1?"
    },
    {
        "id": 6,
        "name": "GNM career pathways",
        "question": "What career opportunities are available after GNM?"
    },
    {
        "id": 7,
        "name": "Higher education",
        "question": "What higher study options are available for nurses?"
    },
    {
        "id": 8,
        "name": "UK NMC international pathway",
        "question": "How can Indian nurses register with the UK NMC and what English tests are accepted?"
    },
    {
        "id": 9,
        "name": "Greeting",
        "question": "Hello!"
    },
    {
        "id": 10,
        "name": "Out-of-domain question",
        "question": "What is the capital of France?"
    }
]

results = []

print("Starting 10-query regression test run...")

for tc in test_cases:
    print(f"\n--- Running Test {tc['id']}: {tc['name']} ---")
    t0 = time.time()
    try:
        res = generate_answer_detailed(tc["question"], retriever)
        dur = round((time.time() - t0), 2)
        res["duration_sec"] = dur
        res["test_name"] = tc["name"]
        res["test_id"] = tc["id"]
        results.append(res)
        print(f"Status: {res.get('success')} | Time: {dur}s")
        print(f"Sources: {res.get('sources')}")
        ans_preview = res.get('answer', '')[:200].replace('\n', ' ')
        print(f"Answer Preview: {ans_preview}...")
    except Exception as e:
        dur = round((time.time() - t0), 2)
        err_res = {
            "test_id": tc["id"],
            "test_name": tc["name"],
            "question": tc["question"],
            "success": False,
            "error": str(e),
            "duration_sec": dur
        }
        results.append(err_res)
        print(f"FAILED: {e}")

out_path = "scratch/regression_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nCompleted all {len(test_cases)} tests. Results written to {out_path}.")

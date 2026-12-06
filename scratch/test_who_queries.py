import urllib.request
import json
import time

test_queries = [
    # Required variations of 'who are you'
    "Who are you?",
    "who are you",
    "WHO ARE YOU",
    "Who are you!!!",
    "  who are you  ",
    
    # Required variations of greetings
    "Hi",
    "hi!",
    "HELLO",
    "hello",
    "Hey",
    "good morning",
    
    # Required conversational & capability inquiries
    "What can you do",
    "what can you do?",
    "How can you help me",
    "how can you help me?",
    "Thank you",
    "thank you!",
    "thanks a lot"
]

results = []
print("Testing Phase 11.1 Intent Normalization against live /api/chat...\n")

for q in test_queries:
    t0 = time.time()
    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/chat",
        data=json.dumps({"question": q}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Origin": "http://127.0.0.1:5173"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            dur = round(time.time() - t0, 3)
            data = json.loads(res.read().decode("utf-8"))
            ans = data.get("answer", "").strip()
            sources = data.get("sources", [])
            success = data.get("success", False)
            
            # Check fast conversational bypass (0 sources, instant response)
            passed = success and len(sources) == 0 and len(ans) > 0
            
            entry = {
                "query": q,
                "passed": passed,
                "duration_s": dur,
                "answer": ans,
                "sources_count": len(sources)
            }
            results.append(entry)
            print(f"[{'PASS' if passed else 'FAIL'}] {repr(q):25} -> ({dur}s) {ans[:65]}...")
    except Exception as e:
        print(f"[FAIL] {repr(q):25} -> ERROR: {e}")
        results.append({
            "query": q,
            "passed": False,
            "error": str(e)
        })

summary_file = "scratch/phase11_1_test_results.json"
with open(summary_file, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

all_passed = all(r.get("passed", False) for r in results)
print(f"\nTotal Tests: {len(results)} | Passed: {sum(1 for r in results if r.get('passed'))} | All Passed: {all_passed}")

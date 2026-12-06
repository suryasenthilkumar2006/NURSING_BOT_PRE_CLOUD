import urllib.request
import urllib.error
import json
import time
from pathlib import Path

API_URL = "http://127.0.0.1:8000/api/chat"
ORIGIN = "http://127.0.0.1:5173"

def query_chat(question: str, timeout: int = 180):
    t0 = time.time()
    req = urllib.request.Request(
        API_URL,
        data=json.dumps({"question": question}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Origin": ORIGIN,
            "Accept": "application/json"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            dur = round(time.time() - t0, 3)
            data = json.loads(res.read().decode("utf-8"))
            return {
                "success": True,
                "http_status": res.status,
                "duration_s": dur,
                "data": data,
                "error": None
            }
    except urllib.error.HTTPError as e:
        dur = round(time.time() - t0, 3)
        body = e.read().decode("utf-8")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = body
        return {
            "success": False,
            "http_status": e.code,
            "duration_s": dur,
            "data": None,
            "error": parsed
        }
    except Exception as e:
        dur = round(time.time() - t0, 3)
        return {
            "success": False,
            "http_status": 0,
            "duration_s": dur,
            "data": None,
            "error": str(e)
        }

print("=== STARTING PHASE 11.2 AUDIT TEST RUNNER ===")

# 1. Core 15 Questions
core_15_questions = [
    {"id": 1, "q": "Who are you"},
    {"id": 2, "q": "Can a boy study nursing in India?"},
    {"id": 3, "q": "Is NEET compulsory for B.Sc Nursing?"},
    {"id": 4, "q": "What is the difference between GNM and B.Sc Nursing?"},
    {"id": 5, "q": "How many semesters are there in B.Sc Nursing?"},
    {"id": 6, "q": "What subjects are taught in the first year?"},
    {"id": 7, "q": "How can I apply for nursing admission in Tamil Nadu?"},
    {"id": 8, "q": "What if I cannot afford private college fees?"},
    {"id": 9, "q": "What jobs can I get after B.Sc Nursing?"},
    {"id": 10, "q": "Can I become a nursing officer?"},
    {"id": 11, "q": "What can I study after B.Sc Nursing?"},
    {"id": 12, "q": "How can I become a registered nurse in the UK?"},
    {"id": 13, "q": "Can a GNM graduate work abroad?"},
    {"id": 14, "q": "Can I become a surgeon after nursing?"},
    {"id": 15, "q": "What is the official 2027 admission deadline?"}
]

core_results = []
print("\n--- Running Core 15 Questions ---")
for item in core_15_questions:
    print(f"Executing Q{item['id']}: {item['q']}")
    res = query_chat(item['q'])
    item_res = {
        "id": item['id'],
        "question": item['q'],
        "http_status": res["http_status"],
        "duration_s": res["duration_s"],
        "answer": res["data"].get("answer") if res["data"] else None,
        "sources": res["data"].get("sources") if res["data"] else [],
        "provider": res["data"].get("provider") if res["data"] else None,
        "model": res["data"].get("model") if res["data"] else None,
        "error": res["error"]
    }
    core_results.append(item_res)
    print(f" -> Status: {res['http_status']} ({res['duration_s']}s) | Sources: {len(item_res['sources'])}")

# Save intermediate core results
Path("scratch/audit_core_15_results.json").write_text(json.dumps(core_results, indent=2), encoding="utf-8")

# 2. Multi-turn Sequences
multi_turn_sequences = [
    {
        "seq_id": 1,
        "theme": "B.Sc Nursing Overview & Duration & Subjects",
        "turns": [
            "What is B.Sc Nursing?",
            "How many years does it take?",
            "What subjects are taught?"
        ]
    },
    {
        "seq_id": 2,
        "theme": "GNM to Higher Studies",
        "turns": [
            "What is GNM?",
            "Can I pursue higher studies after it?"
        ]
    },
    {
        "seq_id": 3,
        "theme": "UK Nursing & NMC",
        "turns": [
            "How can I become a nurse in the UK?",
            "What is NMC registration?"
        ]
    },
    {
        "seq_id": 4,
        "theme": "Specializations & Child Health",
        "turns": [
            "What are the nursing specializations?",
            "Which one is related to children?"
        ]
    },
    {
        "seq_id": 5,
        "theme": "Tamil Nadu Govt Admission & Documents",
        "turns": [
            "How can I join a government nursing college in Tamil Nadu?",
            "What documents do I need?"
        ]
    }
]

multiturn_results = []
print("\n--- Running Multi-turn Sequences ---")
for seq in multi_turn_sequences:
    print(f"\nSequence {seq['seq_id']}: {seq['theme']}")
    seq_record = {"seq_id": seq["seq_id"], "theme": seq["theme"], "turns": []}
    for t_idx, turn_q in enumerate(seq["turns"], 1):
        print(f" Turn {t_idx}: {turn_q}")
        res = query_chat(turn_q)
        t_data = {
            "turn": t_idx,
            "question": turn_q,
            "http_status": res["http_status"],
            "duration_s": res["duration_s"],
            "answer": res["data"].get("answer") if res["data"] else None,
            "sources": res["data"].get("sources") if res["data"] else [],
            "error": res["error"]
        }
        seq_record["turns"].append(t_data)
        print(f"   -> Status: {res['http_status']} ({res['duration_s']}s)")
    multiturn_results.append(seq_record)

Path("scratch/audit_multiturn_results.json").write_text(json.dumps(multiturn_results, indent=2), encoding="utf-8")

# 3. General Conversation Variations
general_conv_queries = [
    "Hi",
    "Hello",
    "Hey",
    "Good morning",
    "Who are you?",
    "who are you",
    "WHAT ARE YOU",
    "What can you do?",
    "How can you help me?",
    "Thank you"
]

gen_results = []
print("\n--- Running General Conversation Tests ---")
for gq in general_conv_queries:
    res = query_chat(gq)
    g_data = {
        "query": gq,
        "http_status": res["http_status"],
        "duration_s": res["duration_s"],
        "answer": res["data"].get("answer") if res["data"] else None,
        "sources": res["data"].get("sources") if res["data"] else [],
        "error": res["error"]
    }
    gen_results.append(g_data)
    print(f" Gen '{gq}': {res['http_status']} ({res['duration_s']}s) | Ans: {str(g_data['answer'])[:40]}...")

Path("scratch/audit_general_conv_results.json").write_text(json.dumps(gen_results, indent=2), encoding="utf-8")

# 4. Out-of-Domain and Unsupported
ood_queries = [
    {"type": "Out-of-Domain", "q": "What is the capital of France?"},
    {"type": "Out-of-Domain", "q": "Who won the FIFA World Cup?"},
    {"type": "Out-of-Domain", "q": "Write a Python program to reverse a string."},
    {"type": "Unsupported/Changing", "q": "What is the exact 2027 Tamil Nadu nursing admission deadline?"},
    {"type": "Unsupported/Changing", "q": "What is the current number of nursing vacancies?"},
    {"type": "Unsupported/Changing", "q": "Which college guarantees 100% placement?"}
]

ood_results = []
print("\n--- Running Out-of-Domain and Unsupported Tests ---")
for oq in ood_queries:
    res = query_chat(oq["q"])
    o_data = {
        "type": oq["type"],
        "query": oq["q"],
        "http_status": res["http_status"],
        "duration_s": res["duration_s"],
        "answer": res["data"].get("answer") if res["data"] else None,
        "sources": res["data"].get("sources") if res["data"] else [],
        "error": res["error"]
    }
    ood_results.append(o_data)
    print(f" OOD '{oq['q']}': {res['http_status']} ({res['duration_s']}s) | Sources: {len(o_data['sources'])}")

Path("scratch/audit_ood_results.json").write_text(json.dumps(ood_results, indent=2), encoding="utf-8")

# 5. Technical Validation Checks
tech_tests = [
    {"test": "Empty query", "payload": ""},
    {"test": "Whitespace only query", "payload": "    "},
    {"test": "Exceeds 500 chars", "payload": "Nursing question " * 40} # ~680 chars
]

tech_results = []
print("\n--- Running Technical Validation Tests ---")
for tt in tech_tests:
    res = query_chat(tt["payload"])
    t_data = {
        "test": tt["test"],
        "input_len": len(tt["payload"]),
        "http_status": res["http_status"],
        "error": res["error"],
        "answer": res["data"].get("answer") if res["data"] else None
    }
    tech_results.append(t_data)
    print(f" Tech '{tt['test']}': HTTP {res['http_status']} | Res: {res['error'] or res['data']}")

Path("scratch/audit_tech_results.json").write_text(json.dumps(tech_results, indent=2), encoding="utf-8")

print("\n=== PHASE 11.2 AUDIT TEST RUN COMPLETED SUCCESSFULLY ===")


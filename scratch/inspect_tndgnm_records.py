import json

with open("data/processed/json/TN_DGNM_2026_27_RAG_Knowledge_Base.json", "r", encoding="utf-8-sig") as f:
    d = json.load(f)

for r in d.get("records", [])[:20]:
    rid = r.get("id")
    if rid in ["TNDGNM00009", "TNDGNM00010", "TNDGNM00011", "TNDGNM00012", "TNDGNM00013", "TNDGNM00014"]:
        print(f"ID: {rid}")
        print(f"Title: {r.get('title')}")
        print(f"Content: {r.get('content')}")
        print("-" * 50)


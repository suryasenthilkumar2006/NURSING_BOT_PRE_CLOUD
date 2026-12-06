import json

with open("data/processed/json/TN_BSc_Nursing_2026_27_RAG_Knowledge_Base.json", "r", encoding="utf-8-sig") as f:
    d = json.load(f)

for r in d.get("records", []):
    txt = json.dumps(r)
    if "gender" in txt.lower() or "ratio" in txt.lower() or "men:women" in txt.lower():
        print(f"Record ID: {r.get('id')}")
        print(f"Title: {r.get('title')}")
        print(f"Content: {r.get('content')}")
        print(f"Structured Data: {r.get('structured_data')}")
        print("-" * 50)


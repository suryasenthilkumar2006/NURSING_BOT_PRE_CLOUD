import json

with open("data/processed/json/TN_DGNM_2026_27_RAG_Knowledge_Base.json", "r", encoding="utf-8-sig") as f:
    d = json.load(f)

for r in d.get("records", []):
    txt = json.dumps(r)
    if any(k in txt.lower() for k in ["gender", "male", "female", "men", "women", "boy", "girl", "ratio"]):
        print(f"Record ID: {r.get('id')}")
        print(f"Title: {r.get('title')}")
        print(f"Content: {r.get('content')}")
        print(f"Structured Data: {r.get('structured_data')}")
        print("-" * 50)


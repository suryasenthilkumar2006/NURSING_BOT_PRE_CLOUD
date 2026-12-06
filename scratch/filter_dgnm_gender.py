import json

with open("data/processed/json/TN_DGNM_2026_27_RAG_Knowledge_Base.json", "r", encoding="utf-8-sig") as f:
    d = json.load(f)

for r in d.get("records", []):
    txt = json.dumps(r)
    # Check if male, female, men, women, gender appears as whole word
    import re
    if re.search(r"\b(male|female|men|women|gender|boys|girls)\b", txt, re.I):
        print(f"Record ID: {r.get('id')}")
        print(f"Title: {r.get('title')}")
        print(f"Content: {r.get('content')}")
        print("-" * 50)


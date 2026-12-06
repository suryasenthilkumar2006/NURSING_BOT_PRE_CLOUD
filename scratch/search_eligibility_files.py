import json
from pathlib import Path

p = Path("data/processed/json")
for f in sorted(p.glob("*BSc*.json")):
    print(f"\n=== File: {f.name} ===")
    try:
        with open(f, "r", encoding="utf-8-sig") as fp:
            d = json.load(fp)
            # if list or dict, search text
            def search_obj(obj, prefix=""):
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        search_obj(v, f"{prefix}.{k}")
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        search_obj(item, f"{prefix}[{i}]")
                elif isinstance(obj, str):
                    for kw in ["eligibility", "gender", "male", "female", "both male and female", "sex"]:
                        if kw in obj.lower():
                            print(f"[{kw}] at {prefix}: {obj[:150]}...")
                            break
            search_obj(d)
    except Exception as e:
        print(f"Error {f.name}: {e}")


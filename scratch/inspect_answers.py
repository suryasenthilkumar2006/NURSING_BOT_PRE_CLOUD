import json

with open("scratch/final_stabilization_results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for item in data:
    if item["id"] in ["T02", "T09"]:
        print("="*60)
        print("ID:", item["id"])
        print("QUESTION:", item["question"])
        print("ANSWER:\n", item["answer"])
        print("SOURCES:", item["sources"])


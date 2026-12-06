import json

with open("scratch/full_rag_audit_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

print(f"Loaded {len(results)} results.\n")

for r in results:
    print(f"==================== [{r['id']}] {r['programme']} - {r['category']} ====================")
    print(f"Question: {r['question']}")
    print(f"Sources Cited: {r['sources']}")
    print(f"Answer:\n{r['answer']}\n")


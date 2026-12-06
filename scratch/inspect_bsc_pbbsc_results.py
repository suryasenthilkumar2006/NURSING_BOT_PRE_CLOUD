import json

with open("scratch/full_rag_audit_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

for r in results:
    if r['id'] in ['BSC_03', 'BSC_04', 'BSC_05', 'PBBSC_01', 'PBBSC_02', 'PBBSC_03']:
        print(f"==================== [{r['id']}] {r['programme']} - {r['category']} ====================")
        print(f"Question: {r['question']}")
        print(f"Sources Cited: {r['sources']}")
        print(f"Answer:\n{r['answer']}\n")


import json
from pathlib import Path

p = Path("data/processed/json/BSc_Nursing_Tamil_Nadu_2026-27_RAG_Knowledge_Base.json")
with open(p, "r", encoding="utf-8") as f:
    data = json.load(f)

print("Source Document:", data.get("source_document"))
print("Document Title:", data.get("document_title"))
print("State Scope:", data.get("requested_state_scope"))
print("Academic Year:", data.get("academic_year_requested"))
print("Source Control Note:\n", data.get("source_control_note"))
print("RAG Ingestion Notes:\n", json.dumps(data.get("rag_ingestion_notes"), indent=2))

records = data.get("records", [])
table3_records = []
for r in records:
    c = json.dumps(r)
    if "Table 3" in c or "Communicative English" in c or "Semester I" in c or "Semester" in c:
        table3_records.append(r)

print(f"\nTotal records mentioning Table 3 / Semester: {len(table3_records)}")
for r in table3_records:
    print("=" * 60)
    print(f"Record ID: {r.get('id')}")
    print(f"Section Heading: {r.get('section_heading')}")
    print(f"Category: {r.get('category')}")
    print(f"Page: {r.get('source_page') or r.get('page')}")
    content = r.get("content") or r.get("text") or r.get("chunk_text") or ""
    print(f"Content:\n{content[:600]}")

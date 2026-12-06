import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

r = KnowledgeBaseRetriever()

q = "What are the eligibility requirements for M.Sc Nursing?"
q_lower = q.lower()

# Proper query expansion for M.Sc
expansions = []
if any(w in q_lower for w in ["m.sc", "msc", "master", "postgraduate"]):
    expansions.append("admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks")
else:
    expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

expanded_query = f"{q} {' '.join(expansions)}"
print("Expanded Query:", expanded_query)

vec = r.encode_query(expanded_query)
candidates = r._query_postgres(vec, top_k=50)

print(f"\nRetrieved {len(candidates)} candidates from PostgreSQL.")
for idx, c in enumerate(candidates, 1):
    if "TNMSC00177" in c["id"] or "CR-001" in c["id"]:
        print(f"  Target chunk found at Candidate Rank {idx}: [{c['id']}], dist={c['distance']:.4f}")

# Now test reranking with enhanced faculty penalty
target = r.reranker.get_target_qualification(q)
pairs = [(q, c["text"]) for c in candidates]
scores = r.reranker.model.predict(pairs, batch_size=4, show_progress_bar=False)

ranked = []
for passage, score in zip(candidates, scores):
    raw_score = float(score)
    adjusted_score = raw_score
    metadata = passage.get("metadata") or {}
    passage_text = passage.get("text", "")
    passage_text_lower = passage_text.lower()
    passage_qualification = r.reranker.get_passage_qualification(passage_text, metadata=metadata)
    
    course_meta = str(metadata.get("course") or metadata.get("qualification_title") or metadata.get("qualification_code") or "").lower()
    
    if target:
        target_lower = target.lower()
        if target_lower in course_meta or (passage_qualification and passage_qualification == target):
            adjusted_score += 0.25
        elif passage_qualification is not None and passage_qualification != target:
            adjusted_score -= 0.35

    is_faculty_record = (
        "career area: teaching" in passage_text_lower or
        "career role: principal" in passage_text_lower or
        "career role: vice-principal" in passage_text_lower or
        "career role: professor" in passage_text_lower or
        "career role: assistant professor" in passage_text_lower or
        "career role: associate professor" in passage_text_lower or
        "career role: tutor" in passage_text_lower or
        "career role: lecturer" in passage_text_lower or
        "principal cum professor" in passage_text_lower or
        "professor / principal" in passage_text_lower or
        "assistant professor" in passage_text_lower or
        "associate professor" in passage_text_lower or
        "vice-principal" in passage_text_lower or
        "teaching experience" in passage_text_lower
    )

    # For student admission queries on M.Sc / B.Sc / GNM, penalize faculty employment records heavily
    if not any(w in q_lower for w in ["assistant professor", "associate professor", "professor", "principal", "lecturer", "tutor"]):
        if is_faculty_record:
            adjusted_score -= 2.50

    ranked.append({
        "id": passage["id"],
        "raw": raw_score,
        "adj": adjusted_score,
        "source": metadata.get("source_file"),
        "is_faculty": is_faculty_record,
        "text": passage["text"]
    })

ranked.sort(key=lambda x: x["adj"], reverse=True)

print("\n--- TOP 5 RERANKED PASSAGES ---")
for idx, res in enumerate(ranked[:5], 1):
    print(f"Rank {idx}: [{res['id']}] (Raw: {res['raw']:.4f}, Adj: {res['adj']:.4f})")
    print(f"  Source: {res['source']}, IsFaculty: {res['is_faculty']}")
    print(f"  Snippet: {res['text'][:160].replace(chr(10), ' ')}")


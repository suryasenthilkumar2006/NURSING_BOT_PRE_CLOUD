import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

r = KnowledgeBaseRetriever()

q = "Can an Arts student apply for GNM in Tamil Nadu?"
exp = "10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects"
expanded_q = f"{q} {exp}"
vec = r.encode_query(expanded_q)
candidates = r._query_postgres(vec, top_k=50)

# Simulate reranking with the 10% seat quota boost for arts/commerce queries
q_low = q.lower()
is_arts = any(w in q_low for w in ["art", "arts", "commerce", "humanities"])

pairs = [(q, c["text"]) for c in candidates]
scores = r.reranker.model.predict(pairs)

ranked = []
for c, s in zip(candidates, scores):
    raw = float(s)
    adj = raw
    text_low = c["text"].lower()
    
    # Qualification alignment
    target = r.reranker.get_target_qualification(q)
    qual = r.reranker.get_passage_qualification(c["text"], c["metadata"])
    if target and qual:
        if qual == target:
            adj += 0.25
        else:
            adj -= 0.35

    # Arts/Commerce quota boost
    if is_arts and ("10% of seats" in text_low or "10% seat subject group" in text_low):
        adj += 3.5

    ranked.append({
        "id": c["id"],
        "raw": raw,
        "adj": adj,
        "text": c["text"]
    })

ranked.sort(key=lambda x: x["adj"], reverse=True)
print("\n--- SIMULATED TOP 5 WITH ARTS QUOTA BOOST ---")
for idx, res in enumerate(ranked[:5], 1):
    print(f"Rank {idx}: [{res['id']}] (Raw: {res['raw']:.4f}, Adj: {res['adj']:.4f})")
    print("  Snippet:", res["text"][:140].replace('\n', ' '))

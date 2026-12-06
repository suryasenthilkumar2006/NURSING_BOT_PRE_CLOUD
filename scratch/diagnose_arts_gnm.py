import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from retriever import KnowledgeBaseRetriever

retriever = KnowledgeBaseRetriever()
query = "Can an Arts student apply for GNM in Tamil Nadu?"
print(f"--- Diagnosing query: '{query}' ---")

# Let's inspect raw candidates before reranking
q_lower = query.lower()
expansions = []
if any(w in q_lower for w in ["syllabus", "subject", "subjects", "curriculum", "course structure"]):
    expansions.append("subjects components curriculum programme structure")
if any(w in q_lower for w in ["years", "how long", "duration", "period", "semesters", "semester", "year"]):
    expansions.append("programme duration academic years semesters curriculum structure")
if any(w in q_lower for w in ["eligibility", "eligible", "admission criteria", "qualifying examination", "qualifying exam", "requirements to join", "requirements to study"]):
    expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

print(f"Expansions applied: {expansions}")
query_vector = retriever.encode_query(query)
candidates = retriever._query_postgres(query_vector, top_k=50)

print(f"\nTop 50 pgvector candidates count: {len(candidates)}")
found = False
for idx, c in enumerate(candidates):
    text = c['text']
    if "10% of seats" in text or "Arts" in text or "arts" in text.lower():
        print(f"Rank #{idx+1} [Distance: {c['distance']:.4f}] ({c['metadata'].get('source_file')}):")
        print(text[:200])
        print("-" * 50)
        found = True

if not found:
    print("No chunk with '10% of seats' or 'Arts' found in the top 50 pgvector candidates.")

# Now rerank
reranked = retriever.reranker.rerank(query, candidates, top_k=5)
print("\nTop 5 Reranked:")
for idx, r in enumerate(reranked):
    print(f"#{idx+1} [Rerank Score: {r.get('rerank_score'):.4f}] ({r['metadata'].get('source_file')}):")
    print(r['text'][:200])
    print("-" * 50)


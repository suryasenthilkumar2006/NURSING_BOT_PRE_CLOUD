import sys
import re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
import requests

# Test retrieval for T02 and T09
r = KnowledgeBaseRetriever()

print("=" * 60)
print("TESTING RETRIEVAL FOR T02:")
q2 = "Can an Arts student apply for GNM in Tamil Nadu?"
res2 = r.search(q2, final_top_k=3)
for i, item in enumerate(res2, 1):
    print(f"Rank {i}: [{item['id']}] Source: {item['metadata'].get('source_file')}")
    print("  Text Snippet:", item['text'][:150].replace('\n', ' '))

print("\n" + "=" * 60)
print("TESTING RETRIEVAL FOR T09 with pathway expansion:")
q9 = "Can a GNM graduate apply for M.Sc Nursing?"
exp9 = "B.Sc. Nursing Degree or Post Basic B.Sc Nursing eligibility prerequisite upgrade degree"
vec9 = r.encode_query(f"{q9} {exp9}")
candidates9 = r._query_postgres(vec9, top_k=50)
reranked9 = r.reranker.rerank(q9, candidates9, top_k=3)
for i, item in enumerate(reranked9, 1):
    print(f"Rank {i}: [{item['id']}] Source: {item['metadata'].get('source_file')}")
    print("  Text Snippet:", item['text'][:150].replace('\n', ' '))


import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

r = KnowledgeBaseRetriever()

for q in [
    "Can an Arts student apply for GNM in Tamil Nadu?",
    "Can a GNM graduate apply for M.Sc Nursing?"
]:
    print("=" * 60)
    print("QUERY:", q)
    results = r.search(q, final_top_k=3)
    for i, res in enumerate(results, 1):
        print(f"Rank {i}: [{res['id']}] (Dist: {res.get('distance', 0):.4f}, Adj: {res.get('adjusted_score', 0):.4f})")
        print("  Source:", res['metadata'].get('source_file'))
        print("  Text Snippet:", res['text'][:200].replace('\n', ' '))


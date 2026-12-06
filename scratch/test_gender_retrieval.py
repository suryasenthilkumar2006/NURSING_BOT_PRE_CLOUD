import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

def test_retrieval():
    retriever = KnowledgeBaseRetriever(backend="postgres")
    
    questions = [
        "Can a boy study nursing in India?",
        "Are male students eligible for B.Sc Nursing?",
        "Can male students pursue GNM?",
        "Can boys apply for B.Sc Nursing in Tamil Nadu?",
        "Can male students join government nursing colleges in Tamil Nadu?",
        "Are there gender restrictions in Tamil Nadu GNM admissions?",
        "Are there any institution-specific gender restrictions?",
        "Can a male student become a nursing officer?"
    ]
    
    print("\n=== TESTING RETRIEVAL AFTER INGESTION & QUERY EXPANSION ===")
    for q in questions:
        print(f"\nQuery: {q}")
        res = retriever.search(q, final_top_k=3)
        for i, r in enumerate(res):
            src = r["metadata"].get("source_file", "unknown")
            score = r.get("rerank_score", 0)
            topic = r["metadata"].get("topic", "")
            print(f"  [{i+1}] Source: {src} | Rerank Score: {score:.4f} | Topic: {topic}")
            snippet = r["text"][:180].replace("\n", " ")
            print(f"      {snippet}...")

if __name__ == "__main__":
    test_retrieval()


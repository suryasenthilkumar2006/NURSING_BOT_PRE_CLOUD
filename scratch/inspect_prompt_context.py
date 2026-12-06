import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

def dump_context():
    retriever = KnowledgeBaseRetriever(backend="postgres")
    
    questions = [
        "How many years is B.Sc Nursing?",
        "What are the career opportunities after B.Sc Nursing?",
        "What is the eligibility for GNM nursing?"
    ]
    
    for q in questions:
        print("=" * 70)
        print("QUESTION:", q)
        print("=" * 70)
        results = retriever.search(q, final_top_k=5)
        
        context_parts = []
        for i, r in enumerate(results, 1):
            src = r["metadata"].get("source_file", "unknown")
            context_parts.append(f"[Source {i}: {src}]\n{r['text']}")
            
        full_context = "\n\n".join(context_parts)
        print(full_context)
        print("\n")

if __name__ == "__main__":
    dump_context()


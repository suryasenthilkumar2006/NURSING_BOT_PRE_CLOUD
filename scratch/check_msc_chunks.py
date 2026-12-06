import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from retriever import KnowledgeBaseRetriever
r = KnowledgeBaseRetriever(backend='chroma')

queries = [
    "What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?",
    "What is the eligibility for M.Sc Nursing",
    "M.Sc Nursing eligibility criteria percentage experience",
]

for q in queries:
    print(f"\n==========================================")
    print(f"QUERY: {q}")
    print(f"==========================================")
    res = r.search(q, final_top_k=3)
    for i, c in enumerate(res):
        src = c.get('metadata', {}).get('source_file') or c.get('metadata', {}).get('file_name')
        print(f"[{i+1}] Source: {src} (Score: {c.get('score', 0):.4f})")
        print(f"Content: {c.get('text', '')[:300]}...\n")

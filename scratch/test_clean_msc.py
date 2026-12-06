import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from retriever import KnowledgeBaseRetriever
r = KnowledgeBaseRetriever(backend='chroma')
res = r.search('What is the eligibility for M.Sc Nursing', final_top_k=5)
for i, c in enumerate(res):
    src = c.get('metadata', {}).get('source_file')
    print(f"[{i+1}] Source: {src} (Score: {c.get('score')})")
    print(c.get('text', '')[:300])
    print("-" * 50)


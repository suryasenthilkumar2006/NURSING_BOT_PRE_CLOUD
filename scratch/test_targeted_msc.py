import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from retriever import KnowledgeBaseRetriever
r = KnowledgeBaseRetriever(backend='chroma')
res = r.search('M.Sc Nursing admission eligibility criteria B.Sc degree 55% aggregate marks 1 year experience registration RN RM', final_top_k=3)
for i, c in enumerate(res):
    src = c.get('metadata', {}).get('source_file')
    print(f"[{i+1}] Source: {src}")
    print(c.get('text', '')[:350])
    print("-" * 50)


import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from retriever import KnowledgeBaseRetriever
r = KnowledgeBaseRetriever(backend='chroma')

q = "What is the eligibility for M.Sc Nursing"
q_exp = f"{q} admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks"

query_vector = r.encode_query(q_exp)
candidates = r._query_chroma(query_vector, top_k=20)
reranked = r.reranker.rerank(question=q_exp, passages=candidates, top_k=3)

for i, c in enumerate(reranked):
    src = c.get('metadata', {}).get('source_file')
    print(f"[{i+1}] Source: {src}")
    print(c.get('text', '')[:350])
    print("-" * 50)


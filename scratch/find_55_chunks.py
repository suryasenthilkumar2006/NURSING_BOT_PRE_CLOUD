import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from retriever import KnowledgeBaseRetriever
r = KnowledgeBaseRetriever(backend='chroma')

res = r.chroma_collection.get(include=['documents', 'metadatas'])
docs = res['documents']
metas = res['metadatas']

print(f"Total documents in Chroma: {len(docs)}")

msc_55 = []
for i, d in enumerate(docs):
    if "55%" in d and ("m.sc" in d.lower() or "msc" in d.lower()):
        msc_55.append((i, metas[i], d))

print(f"Found {len(msc_55)} chunks mentioning 55% and M.Sc:")
for i, m, d in msc_55:
    src = m.get('source_file') or m.get('file_name')
    print(f"\n--- Source: {src} ---")
    print(d[:400])

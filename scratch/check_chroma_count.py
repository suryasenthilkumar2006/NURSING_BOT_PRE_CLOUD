import chromadb

client = chromadb.PersistentClient(path="chroma_db")
cols = client.list_collections()
for c in cols:
    print(f"Collection: {c.name}, Count: {c.count()}")

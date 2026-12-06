import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection
import chromadb

conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM nursing_documents;")
pg_count = cur.fetchone()[0]
conn.close()

chroma_client = chromadb.PersistentClient(path="./chroma_db")
coll = chroma_client.get_collection("tnnmc_knowledge_base_production_v2")
chroma_count = coll.count()

print(f"PostgreSQL nursing_documents count: {pg_count} (Expected: 2945)")
print(f"ChromaDB collection count: {chroma_count} (Expected: 2937)")
assert pg_count == 2945, f"PostgreSQL count mismatch: {pg_count}"
assert chroma_count == 2937, f"ChromaDB count mismatch: {chroma_count}"
print("DATABASE VERIFICATION PASSED PERFECTLY!")

import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== Post Basic BSc Tables ===")
cur.execute("""
    SELECT id, metadata->>'title' as title, content
    FROM nursing_documents
    WHERE source_file = 'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base.json'
      AND (content ILIKE '%GNM%' OR content ILIKE '%Diploma%' OR content ILIKE '%entry%' OR content ILIKE '%Registration%')
    LIMIT 15;
""")
for r in cur.fetchall():
    print(f"\nID: {r[0]} | Title: {r[1]}")
    print(r[2][:300])

conn.close()


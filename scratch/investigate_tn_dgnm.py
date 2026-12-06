import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== TN DGNM ELIGIBILITY & ADMISSION CHUNKS ===")
cur.execute("""
    SELECT id, metadata->>'title' as title, metadata->>'category' as category, content 
    FROM nursing_documents 
    WHERE source_file = 'TN_DGNM_2026_27_RAG_Knowledge_Base.json'
      AND (content ILIKE '%eligib%' OR content ILIKE '%qualification%' OR content ILIKE '%mark%' OR content ILIKE '%age%')
    ORDER BY id;
""")
rows = cur.fetchall()
print(f"Total found: {len(rows)}")
for r in rows:
    print(f"\nID: {r[0]} | Title: {r[1]} | Category: {r[2]}")
    print(f"Content: {r[3][:250]}...")

conn.close()


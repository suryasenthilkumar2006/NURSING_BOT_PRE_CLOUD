import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== ALL GNM ADMISSION CHUNKS IN PostgreSQL ===")
cur.execute("""
    SELECT id, source_file, metadata->>'title' as title, metadata->>'category' as category, content 
    FROM nursing_documents 
    WHERE (content ILIKE '%GNM%' OR content ILIKE '%DGNM%') 
      AND (content ILIKE '%eligib%' OR content ILIKE '%minimum marks%' OR content ILIKE '%age%')
    LIMIT 20;
""")
rows = cur.fetchall()
print(f"Total found matching criteria: {len(rows)}")
for r in rows:
    print(f"\nID: {r[0]}")
    print(f"Source: {r[1]} | Title: {r[2]} | Category: {r[3]}")
    print(f"Content snippet: {r[4][:300]}...")

conn.close()


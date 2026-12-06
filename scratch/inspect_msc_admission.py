import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== REAL M.SC NURSING ADMISSION CHUNKS IN POSTGRESQL ===")
cur.execute("""
    SELECT id, source_file, metadata->>'title' as title, metadata->>'category' as category, content
    FROM nursing_documents
    WHERE (source_file ILIKE '%MSc%' OR content ILIKE '%M.Sc%')
      AND (content ILIKE '%admission%' OR content ILIKE '%eligib%')
      AND (content ILIKE '%B.Sc Nursing%' OR content ILIKE '%Basic B.Sc%' OR content ILIKE '%Post Basic B.Sc%')
      AND NOT content ILIKE '%Assistant Professor%'
      AND NOT content ILIKE '%Principal cum Professor%'
    LIMIT 10;
""")
for r in cur.fetchall():
    print(f"\nID: {r[0]} | Source: {r[1]}")
    print(f"Title: {r[2]} | Category: {r[3]}")
    print(f"Content:\n{r[4][:300]}...")

conn.close()


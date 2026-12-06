import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()
cur.execute("""
    SELECT id, content, source_file 
    FROM nursing_documents 
    WHERE content ILIKE '%Post Basic%' 
      AND (content ILIKE '%M.Sc%' OR content ILIKE '%Master%')
      AND (content ILIKE '%GNM%' OR content ILIKE '%General Nursing%')
    LIMIT 5;
""")
rows = cur.fetchall()
for r in rows:
    print("=" * 50)
    print("ID:", r[0])
    print("SOURCE:", r[2])
    print("CONTENT:\n", r[1][:300].replace('\n', ' '))
conn.close()


import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== EXACT SOURCE RECORDS FOR TEACHING EXP & PHD CLAIMS ===")
cur.execute("""
    SELECT id, source_file, metadata, content
    FROM nursing_documents
    WHERE content ILIKE '%3 years teaching experience%'
       OR content ILIKE '%15 years experience with M.Sc%'
       OR content ILIKE '%Ph.D. (N) desirable%'
       OR content ILIKE '%Principal cum Professor%';
""")
for r in cur.fetchall():
    print(f"\nID: {r[0]} | Source: {r[1]}")
    print(f"Metadata: {r[2]}")
    print(f"Content:\n{r[3]}")
    print("=" * 60)

conn.close()


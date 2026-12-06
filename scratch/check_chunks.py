import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("--- Post Basic B.Sc Nursing Chunks ---")
cur.execute("SELECT id, source_file, content FROM nursing_documents WHERE content ILIKE '%Post Basic B.Sc%' AND (content ILIKE '%upgrad%' OR content ILIKE '%diploma%' OR content ILIKE '%2-year%' OR content ILIKE '%bridge%') LIMIT 10;")
for r in cur.fetchall():
    print(f"[{r[0]}] ({r[1]}):\n{r[2][:300]}\n")

conn.close()

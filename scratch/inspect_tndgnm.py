import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT id, content FROM nursing_documents WHERE id LIKE '%TNDGNM00044%' OR id LIKE '%TNDGNM00045%' OR id LIKE '%TNDGNM00046%';")
rows = cur.fetchall()
for r in rows:
    print("="*40)
    print("ID:", r[0])
    print("CONTENT:\n", r[1])
conn.close()

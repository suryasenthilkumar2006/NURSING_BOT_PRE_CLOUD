import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
with conn.cursor() as cur:
    cur.execute("SELECT count(*) FROM nursing_documents;")
    count = cur.fetchone()[0]
    print(f"VERIFIED_DB_COUNT: {count}")
conn.close()

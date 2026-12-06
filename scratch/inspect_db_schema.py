import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
with conn.cursor() as cur:
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'nursing_documents';
    """)
    cols = cur.fetchall()
    print("Columns in nursing_documents:")
    for c in cols:
        print(f" - {c[0]}: {c[1]}")
conn.close()

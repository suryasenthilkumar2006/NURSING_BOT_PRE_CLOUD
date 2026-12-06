import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
with conn.cursor() as cur:
    cur.execute("SELECT id, category, jurisdiction, source_file, metadata FROM nursing_documents LIMIT 1;")
    row = cur.fetchone()
    print("Sample record in nursing_documents:")
    print("ID:", row[0])
    print("Category:", row[1])
    print("Jurisdiction:", row[2])
    print("Source File:", row[3])
    print("Metadata keys:", list(row[4].keys()) if row[4] else None)
    print("Metadata:", row[4])
conn.close()


import psycopg
import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT metadata->>'source_file', COUNT(*)
        FROM nursing_documents
        WHERE LOWER(content) LIKE '%gnm%' OR LOWER(content) LIKE '%dgnm%'
        GROUP BY metadata->>'source_file'
        ORDER BY COUNT(*) DESC;
    """)
    rows = cur.fetchall()
    print("GNM chunks by source file:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

conn.close()


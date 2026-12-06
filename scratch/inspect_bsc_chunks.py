import psycopg
import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT metadata->>'source_file', COUNT(*)
        FROM nursing_documents
        WHERE LOWER(content) LIKE '%b.sc%nursing%' OR LOWER(content) LIKE '%bsc%nursing%'
        GROUP BY metadata->>'source_file'
        ORDER BY COUNT(*) DESC;
    """)
    rows = cur.fetchall()
    print("B.Sc Nursing chunks by source file:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

conn.close()


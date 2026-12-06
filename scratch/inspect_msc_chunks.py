import psycopg
import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT metadata->>'source_file', COUNT(*)
        FROM nursing_documents
        WHERE LOWER(content) LIKE '%m.sc%' OR LOWER(content) LIKE '%msc%' OR LOWER(content) LIKE '%master of science in nursing%'
        GROUP BY metadata->>'source_file'
        ORDER BY COUNT(*) DESC;
    """)
    rows = cur.fetchall()
    print("M.Sc chunks by source file:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

conn.close()


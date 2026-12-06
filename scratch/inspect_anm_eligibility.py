import psycopg
import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT id, metadata->>'source_file', content 
        FROM nursing_documents 
        WHERE LOWER(content) LIKE '%anm%' 
          AND (LOWER(content) LIKE '%eligibility%' OR LOWER(content) LIKE '%duration%' OR LOWER(content) LIKE '%admission%');
    """)
    rows = cur.fetchall()
    print(f"Retrieved {len(rows)} ANM eligibility/admission chunks:")
    for r in rows:
        print(f"\n--- ID: {r[0]} | File: {r[1]} ---")
        print(r[2][:400])

conn.close()


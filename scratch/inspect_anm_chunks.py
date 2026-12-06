import psycopg
import os
import json
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT id, metadata->>'source_file', content 
        FROM nursing_documents 
        WHERE LOWER(content) LIKE '%anm%' OR LOWER(content) LIKE '%auxiliary nurse%'
        LIMIT 10;
    """)
    rows = cur.fetchall()
    print(f"Retrieved {len(rows)} ANM chunks:")
    for r in rows:
        print(f"\n--- ID: {r[0]} | File: {r[1]} ---")
        print(r[2][:300])

conn.close()


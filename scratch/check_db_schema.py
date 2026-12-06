import psycopg
import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")

conn = psycopg.connect(os.environ["DATABASE_URL"])
with conn.cursor() as cur:
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'nursing_documents';
    """)
    cols = cur.fetchall()
    print("Columns in nursing_documents:")
    for c in cols:
        print(f"  - {c[0]}: {c[1]}")

    cur.execute("""
        SELECT tc.constraint_name, tc.constraint_type, kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
        WHERE tc.table_name = 'nursing_documents';
    """)
    cons = cur.fetchall()
    print("\nConstraints:")
    for con in cons:
        print(f"  - {con[0]} ({con[1]} on {con[2]})")

conn.close()


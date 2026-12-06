import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

def inspect_db():
    conn = get_connection()
    with conn.cursor() as cur:
        # Check column names of nursing_documents
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'nursing_documents';
        """)
        cols = cur.fetchall()
        print("Columns in nursing_documents:", cols)

        # Search for male/female/gender/eligibility
        cur.execute("""
            SELECT id, metadata->>'source_file' as src, substring(content, 1, 300) 
            FROM nursing_documents 
            WHERE content ILIKE '%gender%' OR content ILIKE '%male%' OR content ILIKE '%female%' OR content ILIKE '%both male and female%'
            LIMIT 25;
        """)
        rows = cur.fetchall()
        print(f"\nFound {len(rows)} matching rows in nursing_documents:")
        for r in rows:
            print(f"- ID: {r[0]} | Src: {r[1]}")
            print(f"  Snippet: {r[2].replace(chr(10), ' ')}...\n")

if __name__ == "__main__":
    inspect_db()


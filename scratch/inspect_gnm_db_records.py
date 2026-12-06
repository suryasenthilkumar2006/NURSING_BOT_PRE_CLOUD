import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection

conn = get_connection()
with conn.cursor() as cur:
    print("=== GNM ELIGIBILITY RECORDS IN TN_DGNM ===")
    cur.execute("""
        SELECT id, source_file, metadata->>'title' as title, content 
        FROM nursing_documents 
        WHERE source_file = 'TN_DGNM_2026_27_RAG_Knowledge_Base.json'
          AND (content ILIKE '%subject%' OR content ILIKE '%mark%' OR content ILIKE '%age%' OR content ILIKE '%higher secondary%')
        ORDER BY id;
    """)
    rows = cur.fetchall()
    print(f"Total rows found: {len(rows)}")
    for r in rows[:10]:
        print(f"ID: {r[0]} | Title: {r[2]}")
        print(f"Content: {r[3][:200]}...\n")

    print("=== GNM ELIGIBILITY IN GENDER_ELIGIBILITY_REGULATIONS ===")
    cur.execute("""
        SELECT id, source_file, metadata->>'topic' as topic, content
        FROM nursing_documents
        WHERE source_file = 'gender_eligibility_regulations.json'
          AND (content ILIKE '%gnm%' OR content ILIKE '%general nursing%')
        ORDER BY id;
    """)
    rows = cur.fetchall()
    print(f"Total rows found: {len(rows)}")
    for r in rows:
        print(f"ID: {r[0]} | Topic: {r[2]}")
        print(f"Content: {r[3][:250]}...\n")

conn.close()


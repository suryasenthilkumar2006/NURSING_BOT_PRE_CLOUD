import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

print("=== REAL M.SC NURSING ELIGIBILITY IN TN_MSC_NURSING ===")
cur.execute("""
    SELECT id, content
    FROM nursing_documents
    WHERE source_file = 'TN_MSc_Nursing_2026_27_RAG_Knowledge_Base.json'
      AND id LIKE '%TNMSC00177%';
""")
for r in cur.fetchall():
    print(f"=== {r[0]} ===")
    print(r[1])
    print()

print("=== Also check india_higher_education for M.Sc admission record (CR-001) ===")
cur.execute("""
    SELECT id, content
    FROM nursing_documents
    WHERE source_file = 'india_higher_education.json'
      AND (id LIKE '%CR-001%' OR id LIKE '%CR-002%');
""")
for r in cur.fetchall():
    print(f"=== {r[0]} ===")
    print(r[1])
    print()

conn.close()


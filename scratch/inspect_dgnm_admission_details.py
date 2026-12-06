import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

ids = [
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00007_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00008_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00009_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00010_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00011_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00012_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00012_chunk_1',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00013_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00014_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00015_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00031_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00032_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00033_chunk_0',
    'TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00034_chunk_0'
]

cur.execute("SELECT id, content FROM nursing_documents WHERE id = ANY(%s);", (ids,))
for r in cur.fetchall():
    print(f"=== {r[0]} ===")
    print(r[1])
    print()

conn.close()


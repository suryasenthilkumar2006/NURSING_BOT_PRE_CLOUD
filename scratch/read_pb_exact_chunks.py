import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

ids = [
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00052_chunk_0',
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00053_chunk_0',
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00059_chunk_0',
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00067_chunk_0',
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00105_chunk_0',
    'Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00108_chunk_0'
]

cur.execute("SELECT id, content FROM nursing_documents WHERE id = ANY(%s);", (ids,))
for r in cur.fetchall():
    print(f"=== {r[0]} ===")
    print(r[1])
    print()

conn.close()


import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

records = [
    # M.Sc Admission
    "TN_MSc_Nursing_2026_27_RAG_Knowledge_Base_record_TNMSC00177_chunk_1",
    "india_higher_education_hs_CR-001_chunk_0",
    "india_higher_education_hs_CR-001_chunk_1",
    # Post Basic B.Sc Admission
    "Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00053_chunk_0",
    "Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00059_chunk_0",
    "Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00108_chunk_0",
    # GNM Admission
    "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00009_chunk_0",
    "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00010_chunk_0",
    "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00011_chunk_0",
    "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00014_chunk_0",
    # B.Sc Duration & Curriculum
    "BSc_Nursing_Regulation_2023_24_RAG_Knowledge_Base_record_NUR00003_chunk_0",
    # Gender Regulations
    "gender_eligibility_gender_elig_inc_bsc_001_chunk_0",
    "gender_eligibility_gender_elig_inc_gnm_002_chunk_0",
    "gender_eligibility_gender_elig_tn_bsc_004_chunk_0",
    "gender_eligibility_gender_elig_tn_dgnm_005_chunk_0"
]

print("=== VERIFYING PRESENCE OF ALL AUTHORITATIVE EVIDENCE RECORDS ===")
for r_id in records:
    cur.execute("SELECT id, source_file, length(content) FROM nursing_documents WHERE id = %s;", (r_id,))
    row = cur.fetchone()
    if row:
        print(f"FOUND: {row[0]} | Source: {row[1]} | Length: {row[2]} chars")
    else:
        print(f"MISSING: {r_id}")

conn.close()


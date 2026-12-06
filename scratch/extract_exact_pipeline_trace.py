import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from db_connection import get_connection

conn = get_connection()
cur = conn.cursor()

# We can inspect the exact chunks in the database for each case
CASES = [
    {
        "id": "CASE_1",
        "name": "GNM Eligibility",
        "query": "What is the eligibility for GNM nursing?",
        "expansion": "admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age",
        "retrieved_ids": [
            "gender_eligibility_gender_elig_inc_gnm_002_chunk_0",
            "gender_eligibility_gender_elig_tn_dgnm_005_chunk_0",
            "india_career_pathways_qual_GNM_chunk_0"
        ]
    },
    {
        "id": "CASE_2",
        "name": "Arts student eligibility for GNM",
        "query": "Can an Arts student apply for GNM in Tamil Nadu?",
        "expansion": "admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age",
        "retrieved_ids": [
            "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00045_chunk_0",
            "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00015_chunk_0",
            "TN_DGNM_2026_27_RAG_Knowledge_Base_record_TNDGNM00044_chunk_0"
        ]
    },
    {
        "id": "CASE_3",
        "name": "Career opportunities after B.Sc Nursing",
        "query": "What are the career opportunities after B.Sc Nursing?",
        "expansion": "None",
        "retrieved_ids": [
            "india_career_pathways_qual_BSc_Nursing_chunk_0",
            "india_higher_education_hs_CR-002_chunk_0",
            "india_higher_education_hs_CR-039_chunk_0"
        ]
    },
    {
        "id": "CASE_4",
        "name": "Post Basic B.Sc Nursing",
        "query": "What is Post Basic B.Sc Nursing?",
        "expansion": "None",
        "retrieved_ids": [
            "Post_Basic_BSc_Nursing_Tamil_Nadu_RAG_Knowledge_Base_record_PBBSCN00039_chunk_0",
            "india_higher_education_hs_CR-010_chunk_0",
            "india_higher_education_hs_CR-010_chunk_1"
        ]
    },
    {
        "id": "CASE_5",
        "name": "M.Sc Nursing eligibility",
        "query": "What are the eligibility requirements for M.Sc Nursing?",
        "expansion": "admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age",
        "retrieved_ids": [
            "india_career_pathways_qual_MSc_Nursing_chunk_0",
            "india_higher_education_hs_CR-016_chunk_0",
            "india_higher_education_hs_CR-020_chunk_0"
        ]
    },
    {
        "id": "CASE_6",
        "name": "Boys studying nursing",
        "query": "Can a boy study nursing in India?",
        "expansion": "gender eligibility male female candidates admission rules",
        "retrieved_ids": [
            "TN_MSc_Nursing_2026_27_RAG_Knowledge_Base_record_TNMSC00045_chunk_0",
            "gender_eligibility_gender_elig_career_male_008_chunk_0",
            "gender_eligibility_gender_elig_inc_b_sc_001_chunk_0"
        ]
    }
]

print("=== PIPELINE TRACE - EXACT CHUNKS ===")
for c in CASES:
    print(f"\n==========================================")
    print(f"CASE: {c['id']} - {c['name']}")
    print(f"Query: {c['query']}")
    print(f"Expansion: {c['expansion']}")
    print("------------------------------------------")
    for rid in c["retrieved_ids"]:
        cur.execute("SELECT id, source_file, metadata, content FROM nursing_documents WHERE id = %s;", (rid,))
        row = cur.fetchone()
        if row:
            meta = row[2] or {}
            print(f"-> ID: {row[0]}")
            print(f"   Source File: {row[1]}")
            print(f"   Metadata Title: {meta.get('title')}")
            print(f"   Metadata Category/RecordType: {meta.get('category') or meta.get('record_type')}")
            print(f"   Content Snippet:\n   {row[3][:250]}...\n")
        else:
            print(f"-> ID: {rid} NOT FOUND")

conn.close()


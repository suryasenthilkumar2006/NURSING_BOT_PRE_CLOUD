import sys
import json
import logging
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db_connection import get_connection
from sentence_transformers import SentenceTransformer
from psycopg.types.json import Jsonb

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ANMIngestion")

JSON_PATH = Path("data/processed/json/anm_regulations_knowledge_base.json")
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

def ingest_anm_records():
    logger.info("=== STARTING TARGETED ANM RECORD INGESTION ===")
    
    # Step 1: Verify current PostgreSQL record count
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM nursing_documents;")
        initial_count = cur.fetchone()[0]
    logger.info(f"Initial PostgreSQL record count: {initial_count}")
    
    # Step 2: Load ANM records
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)
        
    raw_records = dataset.get("records", [])
    logger.info(f"Loaded {len(raw_records)} ANM records from {JSON_PATH}")

    # Step 3: Load SentenceTransformer embedding model
    logger.info(f"Loading embedding model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)

    # Step 4: Format content and compute embeddings
    prepared_rows = []
    for r in raw_records:
        rec_id = f"anm_regulations_{r['record_id'].lower()}_chunk_0"
        
        # Build comprehensive textual chunk
        if r["record_id"] == "ANM_INC_001":
            content_lines = [
                f"Document: Authoritative Indian Nursing Council (INC) Regulations for ANM Programme",
                f"Topic: {r['topic']}",
                f"Programme: {r['programme']}",
                f"Jurisdiction: {r['jurisdiction']}",
                f"Issuing Authority: {r['issuing_authority']}",
                f"Course Duration: {r['course_duration']}",
                f"Academic Structure: {r['academic_structure']}",
                f"Duration Statement: {r['duration_statement']}",
                f"Source Document: {r['source_document']}",
                f"Source Section/Page: {r['source_page']}",
                f"Official Source URL: {r['source_url']}",
                f"Applicable Academic Year: Current (2026-2027)",
                f"Verification Status: {r['verification_status']}",
                f"Last Verified Date: {r['last_verified']}"
            ]
        elif r["record_id"] == "ANM_INC_002":
            content_lines = [
                f"Document: Authoritative Indian Nursing Council (INC) Regulations for ANM Programme",
                f"Topic: {r['topic']}",
                f"Programme: {r['programme']}",
                f"Jurisdiction: {r['jurisdiction']}",
                f"Issuing Authority: {r['issuing_authority']}",
                f"Qualifying Examination: {r['qualifying_examination']}",
                f"Qualifying Subjects: {r['qualifying_subjects']}",
                f"Minimum Aggregate Marks: {r['minimum_marks']}",
                f"Age Criteria: {r['age_criteria']}",
                f"Gender Eligibility: {r['gender_eligibility']}",
                f"Medical Fitness: {r['medical_fitness']}",
                f"Eligibility Statement: {r['eligibility_statement']}",
                f"Source Document: {r['source_document']}",
                f"Source Section/Page: {r['source_page']}",
                f"Official Source URL: {r['source_url']}",
                f"Applicable Academic Year: Current (2026-2027)",
                f"Verification Status: {r['verification_status']}",
                f"Last Verified Date: {r['last_verified']}"
            ]
        else: # ANM_TN_003
            content_lines = [
                f"Document: Official Tamil Nadu Regulations for Auxiliary Nurse Midwife (ANM / MPHW-F) Programme",
                f"Topic: {r['topic']}",
                f"Programme: {r['programme']}",
                f"Jurisdiction: {r['jurisdiction']}",
                f"Issuing Authority: {r['issuing_authority']}",
                f"Course Duration: {r['course_duration']}",
                f"Gender Eligibility: {r['gender_eligibility']}",
                f"Training Centres: {r['training_centres']}",
                f"Registration on Completion: {r['registration_on_completion']}",
                f"Career Outcomes: {r['career_outcomes']}",
                f"Source Document: {r['source_document']}",
                f"Source Section/Page: {r['source_page']}",
                f"Official Source URL: {r['source_url']}",
                f"Applicable Academic Year: Current (2026-2027)",
                f"Verification Status: {r['verification_status']}",
                f"Last Verified Date: {r['last_verified']}"
            ]
            
        text_content = "\n".join(content_lines)
        
        meta = {
            "record_id": r["record_id"],
            "topic": r["topic"],
            "programme": r["programme"],
            "course": "Auxiliary Nurse Midwife (ANM)",
            "jurisdiction": r["jurisdiction"],
            "source_file": "anm_regulations_knowledge_base.json",
            "source_document": r["source_document"],
            "source_url": r["source_url"],
            "issuing_authority": r["issuing_authority"],
            "verification_status": r["verification_status"],
            "last_verified": r["last_verified"],
            "record_type": "anm_admission_regulation"
        }
        
        emb = model.encode(text_content, normalize_embeddings=True)
        vector_array = np.array(emb, dtype=np.float32)
        
        prepared_rows.append((
            rec_id,
            text_content,
            "anm_regulations_knowledge_base.json",
            "eligibility_and_regulations",
            r["jurisdiction"],
            Jsonb(meta),
            vector_array
        ))

    logger.info(f"Prepared {len(prepared_rows)} rows for insertion.")

    # Step 5: Insert into PostgreSQL (idempotent ON CONFLICT DO UPDATE)
    insert_sql = """
        INSERT INTO nursing_documents (
            id, content, source_file, category, jurisdiction, metadata, embedding
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO UPDATE SET
            content = EXCLUDED.content,
            source_file = EXCLUDED.source_file,
            category = EXCLUDED.category,
            jurisdiction = EXCLUDED.jurisdiction,
            metadata = EXCLUDED.metadata,
            embedding = EXCLUDED.embedding;
    """
    with conn.cursor() as cur:
        cur.executemany(insert_sql, prepared_rows)
    conn.commit()

    # Step 6: Verify final count
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM nursing_documents;")
        final_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM nursing_documents WHERE source_file = 'anm_regulations_knowledge_base.json';")
        anm_count = cur.fetchone()[0]
        
    conn.close()

    logger.info(f"Final PostgreSQL record count: {final_count} (Added {final_count - initial_count} records)")
    logger.info(f"Verified ANM records in DB: {anm_count}")
    
    assert anm_count == len(raw_records), f"Expected {len(raw_records)} ANM records, found {anm_count}"
    assert final_count == initial_count + len(raw_records), f"Count mismatch: {final_count} vs {initial_count + len(raw_records)}"
    logger.info("=== TARGETED ANM INGESTION SUCCESSFULLY COMPLETED ===")

if __name__ == "__main__":
    ingest_anm_records()


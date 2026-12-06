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
logger = logging.getLogger("GenderIngestion")

JSON_PATH = Path("data/processed/json/gender_eligibility_regulations.json")
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

def ingest_gender_records():
    logger.info("=== STARTING TARGETED GENDER RECORD INGESTION ===")
    
    # Step 1: Verify current PostgreSQL record count
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM nursing_documents;")
        initial_count = cur.fetchone()[0]
    logger.info(f"Initial PostgreSQL record count: {initial_count}")
    
    if initial_count != 2937:
        logger.warning(f"Expected 2937 initial records, found {initial_count}. Proceeding with caution.")
        
    # Step 2: Backup snapshot of existing record IDs
    snapshot_path = Path("scratch/db_snapshot_pre_gender_ingest.json")
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM nursing_documents ORDER BY id;")
        existing_ids = [r[0] for r in cur.fetchall()]
    with open(snapshot_path, "w", encoding="utf-8") as f:
        json.dump({"total": len(existing_ids), "ids": existing_ids}, f, indent=2)
    logger.info(f"Saved pre-ingestion snapshot of {len(existing_ids)} IDs to {snapshot_path}")

    # Step 3: Load new gender eligibility records
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)
        
    raw_records = dataset.get("records", [])
    logger.info(f"Loaded {len(raw_records)} gender records from {JSON_PATH}")

    # Step 4: Load existing SentenceTransformer embedding model
    logger.info(f"Loading embedding model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)

    # Step 5: Format content and compute embeddings
    prepared_rows = []
    for r in raw_records:
        rec_id = f"gender_eligibility_{r['record_id'].lower()}_chunk_0"
        
        # Build comprehensive textual chunk
        content_lines = [
            f"Document: Authoritative Gender Eligibility Regulations",
            f"Topic: {r['topic']}",
            f"Programme: {r['programme']}",
            f"Jurisdiction: {r['jurisdiction']}",
            f"Issuing Authority: {r['issuing_authority']}",
            f"Gender Eligibility: {r['gender_eligibility']}",
            f"Eligibility Statement: {r['eligibility_statement']}",
            f"Source Document: {r['source_document']}",
            f"Source Section/Page: {r['source_page']}",
            f"Official Source URL: {r['source_url']}",
            f"Applicable Academic Year: {r['applicable_academic_year']}",
            f"Verification Status: {r['verification_status']}",
            f"Last Verified Date: {r['last_verified']}"
        ]
        text_content = "\n".join(content_lines)
        
        # Metadata dictionary
        meta = {
            "record_id": r["record_id"],
            "topic": r["topic"],
            "programme": r["programme"],
            "jurisdiction": r["jurisdiction"],
            "gender_eligibility": r["gender_eligibility"],
            "source_file": "gender_eligibility_regulations.json",
            "source_document": r["source_document"],
            "source_url": r["source_url"],
            "issuing_authority": r["issuing_authority"],
            "verification_status": r["verification_status"],
            "last_verified": r["last_verified"],
            "record_type": "gender_eligibility_regulation"
        }
        
        emb = model.encode(text_content)
        vector_array = np.array(emb, dtype=np.float32)
        
        prepared_rows.append((
            rec_id,
            text_content,
            "gender_eligibility_regulations.json",
            "eligibility_and_regulations",
            r["jurisdiction"],
            Jsonb(meta),
            vector_array
        ))

    logger.info(f"Prepared {len(prepared_rows)} rows for insertion.")

    # Step 6: Insert into PostgreSQL (idempotent ON CONFLICT DO UPDATE)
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

    # Step 7: Verify final count and record preservation
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM nursing_documents;")
        final_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM nursing_documents WHERE source_file = 'gender_eligibility_regulations.json';")
        gender_count = cur.fetchone()[0]
        
    conn.close()

    logger.info(f"Final PostgreSQL record count: {final_count} (Added {final_count - initial_count} records)")
    logger.info(f"Verified gender records in DB: {gender_count}")
    
    assert gender_count == len(raw_records), f"Expected {len(raw_records)} gender records, found {gender_count}"
    assert final_count == initial_count + len(raw_records), f"Count mismatch: {final_count} vs {initial_count + len(raw_records)}"
    logger.info("=== TARGETED INGESTION SUCCESSFULLY COMPLETED ===")

if __name__ == "__main__":
    ingest_gender_records()


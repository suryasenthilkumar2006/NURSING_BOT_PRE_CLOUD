import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
from db_connection import get_connection

def detailed_gnm_ranking():
    retriever = KnowledgeBaseRetriever(backend="postgres")
    q = "What is the eligibility for GNM nursing?"
    
    q_vec = retriever.encode_query(q)
    
    # Query top 50 from pgvector directly
    candidates = retriever._query_postgres(q_vec, top_k=50)
    print(f"=== TOP 25 PGVECTOR CANDIDATES FOR: '{q}' ===")
    for i, c in enumerate(candidates[:25], 1):
        src = c["metadata"].get("source_file", "unknown")
        cid = c["id"]
        dist = c.get("distance", 0)
        snippet = c["text"][:120].replace("\n", " ")
        print(f"  [{i}] Dist: {dist:.4f} | Src: {src} | ID: {cid}")
        print(f"      Text: {snippet}...")
        
    # Check where TNDGNM00009 and GENDER_ELIG_INC_GNM_002 appear in top 50
    print("\n=== TARGET ADMISSION CHUNKS IN PGVECTOR RESULTS ===")
    found_targets = []
    for i, c in enumerate(candidates, 1):
        cid = c["id"]
        if "tndgnm" in cid.lower() or "gnm" in cid.lower() and "inc" in cid.lower():
            found_targets.append((i, cid, c["metadata"].get("source_file"), c.get("distance")))
    for rank, cid, src, dist in found_targets:
        print(f"  Rank #{rank}: Dist {dist:.4f} | ID: {cid} | Src: {src}")

if __name__ == "__main__":
    detailed_gnm_ranking()


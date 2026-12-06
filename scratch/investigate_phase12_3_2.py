import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
from db_connection import get_connection

def inspect_questions():
    retriever = KnowledgeBaseRetriever(backend="postgres")
    
    questions = [
        "How many years is B.Sc Nursing?",
        "What are the career opportunities after B.Sc Nursing?",
        "What is the eligibility for GNM nursing?"
    ]
    
    print("=" * 70)
    print("INVESTIGATION 1: RETRIEVAL & RERANKING FOR THE 3 QUESTIONS")
    print("=" * 70)
    
    for q in questions:
        print(f"\n>>> QUESTION: '{q}'")
        # Run search
        results = retriever.search(q, final_top_k=5)
        print(f"Top {len(results)} Reranked Passages:")
        for idx, r in enumerate(results, 1):
            src = r["metadata"].get("source_file", "unknown")
            rec_id = r.get("id")
            score = r.get("rerank_score", 0.0)
            category = r.get("category", "")
            snippet = r["text"][:250].replace("\n", " ")
            print(f"  [{idx}] Score: {score:.4f} | Src: {src} | ID: {rec_id} | Cat: {category}")
            print(f"      Text: {snippet}...")
            
    print("\n" + "=" * 70)
    print("INVESTIGATION 2: WHAT GNM ADMISSION ELIGIBILITY RECORDS EXIST IN DB?")
    print("=" * 70)
    conn = get_connection()
    with conn.cursor() as cur:
        # Search for GNM eligibility in TN_DGNM or regulations
        cur.execute("""
            SELECT id, source_file, category, substring(content, 1, 300) 
            FROM nursing_documents 
            WHERE (source_file ILIKE '%dgnm%' OR source_file ILIKE '%gender%')
              AND (content ILIKE '%eligib%' OR content ILIKE '%hsc%' OR content ILIKE '%higher secondary%' OR content ILIKE '%subject%')
            LIMIT 10;
        """)
        rows = cur.fetchall()
        print(f"Found {len(rows)} matching GNM eligibility rows:")
        for r in rows:
            print(f"  - ID: {r[0]} | Src: {r[1]} | Cat: {r[2]}")
            print(f"    Content: {r[3].replace(chr(10), ' ')}...\n")

    print("\n" + "=" * 70)
    print("INVESTIGATION 3: WHY DOES 'india_career_pathways.json' MATCH GNM ELIGIBILITY?")
    print("=" * 70)
    with conn.cursor() as cur:
        cur.execute("""
            SELECT id, source_file, substring(content, 1, 350) 
            FROM nursing_documents 
            WHERE source_file = 'india_career_pathways.json' 
              AND content ILIKE '%GNM%'
            LIMIT 5;
        """)
        rows = cur.fetchall()
        print(f"Found {len(rows)} matching career pathways rows mentioning GNM:")
        for r in rows:
            print(f"  - ID: {r[0]}")
            print(f"    Content: {r[1].replace(chr(10), ' ')}...\n")
            
    print("\n" + "=" * 70)
    print("INVESTIGATION 4: WHAT BSC DURATION RECORDS EXIST IN DB?")
    print("=" * 70)
    with conn.cursor() as cur:
        cur.execute("""
            SELECT id, source_file, category, substring(content, 1, 300)
            FROM nursing_documents
            WHERE (source_file ILIKE '%BSc_Nursing_Regulation%' OR source_file ILIKE '%TN_BSc_Nursing%')
              AND (content ILIKE '%duration%' OR content ILIKE '%four years%' OR content ILIKE '%4 years%' OR content ILIKE '%8 semester%')
            LIMIT 8;
        """)
        rows = cur.fetchall()
        print(f"Found {len(rows)} matching BSc duration rows:")
        for r in rows:
            print(f"  - ID: {r[0]} | Src: {r[1]}")
            print(f"    Content: {r[2].replace(chr(10), ' ')}...\n")

    conn.close()

if __name__ == "__main__":
    inspect_questions()


import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
from db_connection import get_connection

def investigate():
    print("=== INVESTIGATING GENDER ELIGIBILITY ISSUE ===")
    retriever = KnowledgeBaseRetriever(backend="postgres")
    
    test_queries = [
        "Can a boy study nursing in India?",
        "Can male candidates apply for B.Sc Nursing?",
        "Are boys eligible for nursing in Tamil Nadu?",
        "gender eligibility nursing india"
    ]
    
    for q in test_queries:
        print(f"\n==========================================")
        print(f"--- Query: '{q}' ---")
        results = retriever.search(q, final_top_k=5)
        print(f"Retrieved {len(results)} chunks:")
        for i, r in enumerate(results):
            src = r["metadata"].get("source_file", "unknown")
            text_snippet = r["text"][:300].replace("\n", " ")
            print(f"  [{i+1}] Source: {src} | Rerank Score: {r.get('rerank_score', 0):.4f}")
            print(f"      Text: {text_snippet}...")
            
    print("\n=== SEARCHING DB FOR GENDER KEYWORDS ===")
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT id, metadata->>'source_file' as src, text 
            FROM nursing_documents 
            WHERE text ILIKE '%male%' OR text ILIKE '%female%' OR text ILIKE '%gender%' OR text ILIKE '%boy%' OR text ILIKE '%girl%'
            LIMIT 15;
        """)
        rows = cur.fetchall()
        print(f"Found {len(rows)} sample rows mentioning gender terms:")
        for r in rows:
            print(f"  ID: {r[0]} | Src: {r[1]}")
            txt = r[2]
            for kw in ['male', 'female', 'gender', 'boy', 'girl']:
                idx = txt.lower().find(kw)
                if idx != -1:
                    start = max(0, idx - 40)
                    end = min(len(txt), idx + 80)
                    print(f"    Match '{kw}': ...{txt[start:end].replace(chr(10), ' ')}...")
                    break

if __name__ == "__main__":
    investigate()

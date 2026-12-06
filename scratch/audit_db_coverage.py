import json
import psycopg
import os
from collections import Counter
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(r"D:\NURSING CHATBOT\.env")
load_dotenv(dotenv_path=ENV_PATH)

DATABASE_URL = os.environ.get("DATABASE_URL")

def run_audit():
    conn = psycopg.connect(DATABASE_URL)
    results = {}
    
    with conn.cursor() as cur:
        # 1. Total chunk count
        cur.execute("SELECT COUNT(*) FROM nursing_documents;")
        total_count = cur.fetchone()[0]
        results["total_count"] = total_count
        print(f"Total chunks in nursing_documents: {total_count}")
        
        # 2. Chunks by source_file
        cur.execute("""
            SELECT metadata->>'source_file' AS sf, COUNT(*) 
            FROM nursing_documents 
            GROUP BY sf 
            ORDER BY COUNT(*) DESC;
        """)
        source_files = cur.fetchall()
        results["source_files"] = {sf: count for sf, count in source_files}
        print(f"\nSource Files count ({len(source_files)} distinct files):")
        for sf, count in source_files:
            print(f"  - {sf}: {count}")

        # 3. Chunks by qualification/course
        cur.execute("""
            SELECT 
                COALESCE(metadata->>'course', metadata->>'qualification_title', metadata->>'qualification_code', metadata->>'target_course', 'Uncategorized') AS qual,
                COUNT(*)
            FROM nursing_documents
            GROUP BY qual
            ORDER BY COUNT(*) DESC;
        """)
        quals = cur.fetchall()
        results["qualifications"] = {q: count for q, count in quals}
        print("\nQualifications metadata distribution:")
        for q, count in quals[:20]:
            print(f"  - {q}: {count}")

        # 4. Search text for programme mentions
        programmes = {
            "ANM": ["anm", "auxiliary nurse"],
            "GNM": ["gnm", "dgnm", "general nursing and midwifery"],
            "B.Sc Nursing": ["b.sc nursing", "b.sc. nursing", "bsc nursing", "basic b.sc"],
            "Post Basic B.Sc Nursing": ["post basic", "pb b.sc", "pbbsc", "p.b. b.sc"],
            "M.Sc Nursing": ["m.sc nursing", "m.sc. nursing", "msc nursing", "master of science in nursing"]
        }
        
        programme_counts = {}
        for prog, terms in programmes.items():
            clause = " OR ".join([f"LOWER(content) LIKE '%{t}%'" for t in terms])
            cur.execute(f"SELECT COUNT(*) FROM nursing_documents WHERE {clause};")
            cnt = cur.fetchone()[0]
            programme_counts[prog] = cnt
            print(f"\nChunks mentioning {prog}: {cnt}")
            
        results["programme_text_mentions"] = programme_counts

        # 5. Inspect specific records for each programme
        programme_samples = {}
        for prog, terms in programmes.items():
            clause = " OR ".join([f"LOWER(content) LIKE '%{t}%'" for t in terms])
            cur.execute(f"""
                SELECT id, metadata->>'source_file', LEFT(content, 200)
                FROM nursing_documents 
                WHERE {clause}
                LIMIT 5;
            """)
            rows = cur.fetchall()
            programme_samples[prog] = [{"id": r[0], "file": r[1], "snippet": r[2]} for r in rows]

        results["samples"] = programme_samples

        # 6. Check for duplicate chunks (identical text)
        cur.execute("""
            SELECT MD5(content), COUNT(*), MIN(id), MIN(metadata->>'source_file')
            FROM nursing_documents
            GROUP BY MD5(content)
            HAVING COUNT(*) > 1
            ORDER BY COUNT(*) DESC
            LIMIT 20;
        """)
        duplicates = cur.fetchall()
        results["duplicate_groups_count"] = len(duplicates)
        print(f"\nDuplicate content groups found (top 20): {len(duplicates)}")
        for d in duplicates[:10]:
            print(f"  - MD5: {d[0]}, Count: {d[1]}, Sample ID: {d[2]}, File: {d[3]}")

        # 7. Check for seat / vacancy records
        cur.execute("""
            SELECT metadata->>'source_file', COUNT(*)
            FROM nursing_documents
            WHERE LOWER(content) LIKE '%vacancy%' OR LOWER(content) LIKE '%seat matrix%' OR LOWER(content) LIKE '%seats%'
            GROUP BY metadata->>'source_file'
            ORDER BY COUNT(*) DESC;
        """)
        seat_records = cur.fetchall()
        results["seat_records"] = {r[0]: r[1] for r in seat_records}
        print(f"\nSeat/Vacancy content distribution across files:")
        for r in seat_records:
            print(f"  - {r[0]}: {r[1]}")

    conn.close()

    with open("scratch/db_coverage_audit.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("\nSaved DB coverage audit to scratch/db_coverage_audit.json")

if __name__ == "__main__":
    run_audit()


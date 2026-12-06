from pathlib import Path

p = Path("reranker.py")
content = p.read_text(encoding="utf-8")

old_dedup = """        # Deduplicate identical or near-identical chunks to maximize information diversity in top_k
        unique_results = []
        seen_texts = set()
        for r in ranked_results:
            # Check normalized leading words to avoid repeating duplicate prospectus rows
            core_words = [w for w in r["text"].lower().split() if w not in ("document:", "title:", "category:", "source:", "content:")]
            core_sig = " ".join(core_words[:35])
            if core_sig in seen_texts:
                continue
            seen_texts.add(core_sig)
            unique_results.append(r)
            if len(unique_results) == top_k:
                break"""

new_dedup = """        # Deduplicate identical or near-identical chunks to maximize information diversity in top_k
        unique_results = []
        seen_texts = set()
        seen_contents = set()
        for r in ranked_results:
            # Check normalized Content line if present to deduplicate identical rows extracted across multiple tables
            c_match = re.search(r"(?im)^\s*Content\s*:\s*(.+)$", r["text"])
            if c_match:
                c_body = c_match.group(1).strip().lower()
                if c_body in seen_contents:
                    continue
                seen_contents.add(c_body)

            # Check normalized leading words to avoid repeating duplicate prospectus rows
            core_words = [w for w in r["text"].lower().split() if w not in ("document:", "title:", "category:", "source:", "content:")]
            core_sig = " ".join(core_words[:35])
            if core_sig in seen_texts:
                continue
            seen_texts.add(core_sig)
            unique_results.append(r)
            if len(unique_results) == top_k:
                break"""

assert old_dedup in content, "old_dedup not found in reranker.py"
content = content.replace(old_dedup, new_dedup)
p.write_text(content, encoding="utf-8")
print("Successfully updated reranker.py!")


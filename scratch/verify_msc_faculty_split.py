import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
from llm import _call_ollama, NURSING_SYSTEM_INSTRUCTIONS

r = KnowledgeBaseRetriever()

def run_test(q):
    print("=" * 60)
    print("TESTING QUERY:", q)
    q_lower = q.lower()

    # Query expansion
    expansions = []
    if any(w in q_lower for w in ["syllabus", "subject", "subjects", "curriculum", "course structure"]):
        expansions.append("subjects components curriculum programme structure")

    if any(w in q_lower for w in ["years", "how long", "duration", "period", "semesters", "semester", "year"]):
        expansions.append("programme duration academic years semesters curriculum structure")

    if any(w in q_lower for w in [
        "eligibility", "eligible", "admission criteria", "qualifying examination",
        "qualifying exam", "requirements to join", "requirements to study",
        "apply for", "can an", "can a"
    ]):
        if any(w in q_lower for w in ["m.sc", "msc", "master", "postgraduate"]):
            expansions.append("admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks")
        else:
            expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

    if any(w in q_lower for w in ["art", "arts", "commerce", "humanities", "stream", "vocational", "other subject"]):
        expansions.append("10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects vocational arts")

    if any(w in q_lower for w in ["gnm", "general nursing"]) and any(w in q_lower for w in ["m.sc", "msc", "master"]):
        expansions.append("Post Basic B.Sc Nursing degree prerequisite eligibility upgrade M.Sc Nursing")

    expanded_query = f"{q} {' '.join(expansions)}" if expansions else q
    vec = r.encode_query(expanded_query)
    candidates = r._query_postgres(vec, top_k=50)

    target = r.reranker.get_target_qualification(q)
    is_faculty_query = any(w in q_lower for w in [
        "assistant professor", "associate professor", "professor", "principal", "vice principal", "lecturer", "tutor"
    ])
    is_norcet_query = any(w in q_lower for w in ["norcet", "aiims"])
    career_question = any(w in q_lower for w in [
        "career", "job", "jobs", "employment", "work", "salary", "stipend",
        "opportunity", "opportunities", "scope", "roles", "role", "recruit", "hiring", "vacancy", "vacancies"
    ]) or is_faculty_query or is_norcet_query

    admission_or_course_question = any(w in q_lower for w in [
        "eligibility", "eligible", "admission", "requirements to join",
        "requirements to study", "apply for", "qualifying examination",
        "qualifying exam", "how to join", "how to apply", "entrance exam",
        "admission criteria", "cutoff", "cut-off", "seat quota",
        "can an arts", "can a boy", "can a male", "can an", "can a",
        "what is", "explain"
    ])

    pairs = [(q, c["text"]) for c in candidates]
    scores = r.reranker.model.predict(pairs, batch_size=4, show_progress_bar=False)

    ranked = []
    for passage, score in zip(candidates, scores):
        raw_score = float(score)
        adjusted_score = raw_score
        metadata = passage.get("metadata") or {}
        passage_text = passage.get("text", "")
        passage_text_lower = passage_text.lower()
        passage_qualification = r.reranker.get_passage_qualification(passage_text, metadata=metadata)
        
        course_meta = str(metadata.get("course") or metadata.get("qualification_title") or metadata.get("qualification_code") or "").lower()
        
        if target:
            target_lower = target.lower()
            if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                adjusted_score += 0.25
            elif passage_qualification is not None and passage_qualification != target:
                adjusted_score -= 0.35

        is_faculty_record = (
            "career area: teaching" in passage_text_lower or
            "career role: principal" in passage_text_lower or
            "career role: vice-principal" in passage_text_lower or
            "career role: professor" in passage_text_lower or
            "career role: assistant professor" in passage_text_lower or
            "career role: associate professor" in passage_text_lower or
            "career role: tutor" in passage_text_lower or
            "career role: lecturer" in passage_text_lower or
            "principal cum professor" in passage_text_lower or
            "professor / principal" in passage_text_lower or
            "assistant professor" in passage_text_lower or
            "associate professor" in passage_text_lower or
            "vice-principal" in passage_text_lower or
            "teaching experience" in passage_text_lower
        )

        is_hospital_job_record = (
            "norcet" in passage_text_lower or
            "career role: nursing officer" in passage_text_lower
        )

        is_phd_record = (
            "phd" in passage_text_lower or
            "doctoral" in passage_text_lower or
            "cr-003" in passage.get("id", "").lower()
        )

        if admission_or_course_question and not is_faculty_query:
            if is_faculty_record:
                adjusted_score -= 2.50
            if is_phd_record and target != "PhD Nursing":
                adjusted_score -= 2.50

        if admission_or_course_question and not is_norcet_query and not career_question:
            if is_hospital_job_record:
                adjusted_score -= 0.40

        ranked.append({
            "id": passage["id"],
            "raw": raw_score,
            "adj": adjusted_score,
            "text": passage["text"],
            "metadata": metadata
        })

    ranked.sort(key=lambda x: x["adj"], reverse=True)

    # Deduplicate
    unique = []
    seen = set()
    for item in ranked:
        core_words = [w for w in item["text"].lower().split() if w not in ("document:", "title:", "category:", "source:", "content:")]
        sig = " ".join(core_words[:35])
        if sig in seen:
            continue
        seen.add(sig)
        unique.append(item)
        if len(unique) == 3:
            break

    print("TOP 3 RETRIEVED PASSAGES:")
    for i, u in enumerate(unique, 1):
        print(f"Rank {i}: [{u['id']}] (Adj: {u['adj']:.4f})")
        print(f"  Snippet: {u['text'][:150].replace(chr(10), ' ')}")

    # Build prompt and call Ollama
    context_parts = []
    for i, u in enumerate(unique, 1):
        src = u["metadata"].get("source_file", "unknown")
        context_parts.append(f"[Source {i}: {src}]\n{u['text']}")
    context_str = "\n\n".join(context_parts)

    prompt = f"""{NURSING_SYSTEM_INSTRUCTIONS}

CONTEXT:
{context_str}

QUESTION:
{q}

ANSWER:
"""
    ans, tel = _call_ollama(prompt)
    print("\nGENERATED ANSWER:\n", ans)
    return ans

if __name__ == "__main__":
    run_test("What are the eligibility requirements for M.Sc Nursing?")
    run_test("What qualifications are required to become an Assistant Professor in Nursing?")


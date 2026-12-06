import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever

r = KnowledgeBaseRetriever()

q = "What are the eligibility requirements for M.Sc Nursing?"
print("=" * 60)
print("QUERY:", q)

# Trace query expansion
q_lower = q.lower()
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
    expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

if any(w in q_lower for w in ["art", "arts", "commerce", "humanities", "stream", "vocational", "other subject"]):
    expansions.append("10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects vocational arts")

if any(w in q_lower for w in ["gnm", "general nursing"]) and any(w in q_lower for w in ["m.sc", "msc", "master"]):
    expansions.append("Post Basic B.Sc Nursing degree prerequisite eligibility upgrade M.Sc Nursing")

expanded_query = f"{q} {' '.join(expansions)}" if expansions else q
print(f"Expanded Query: {expanded_query}")

vec = r.encode_query(expanded_query)
candidates = r._query_postgres(vec, top_k=50)
print(f"\nRetrieved {len(candidates)} candidates from PostgreSQL.")

# Inspect where TNMSC00177 is in the candidate pool!
tnmsc_found = []
for idx, c in enumerate(candidates, 1):
    if "TNMSC" in c["id"] or "msc" in c["id"].lower():
        tnmsc_found.append((idx, c["id"], c["distance"], c["metadata"].get("source_file")))
print(f"\nM.Sc chunks found in candidates ({len(tnmsc_found)}):")
for item in tnmsc_found[:10]:
    print(f"  Candidate Rank {item[0]}: ID={item[1]}, dist={item[2]:.4f}, source={item[3]}")

# Now inspect Reranker scoring on these candidates
target = r.reranker.get_target_qualification(q)
print(f"\nTarget Qualification identified by reranker: {target}")

is_faculty_query = any(w in q_lower for w in [
    "assistant professor", "associate professor", "professor", "principal", "vice principal", "lecturer", "tutor"
])
is_norcet_query = any(w in q_lower for w in [
    "norcet", "aiims"
])
career_question = any(
    word in q_lower
    for word in [
        "career", "job", "jobs", "employment",
        "work", "salary", "stipend", "opportunity", "opportunities",
        "scope", "roles", "role", "recruit", "hiring", "vacancy", "vacancies", "வேலை"
    ]
) or is_faculty_query or is_norcet_query

admission_or_course_question = any(
    word in q_lower
    for word in [
        "eligibility", "eligible", "admission", "requirements to join",
        "requirements to study", "apply for", "qualifying examination",
        "qualifying exam", "how to join", "how to apply", "entrance exam",
        "admission criteria", "cutoff", "cut-off", "seat quota",
        "can an arts", "can a boy", "can a male", "can an", "can a",
        "what is", "explain"
    ]
)

print(f"is_faculty_query: {is_faculty_query}")
print(f"is_norcet_query: {is_norcet_query}")
print(f"career_question: {career_question}")
print(f"admission_or_course_question: {admission_or_course_question}")

pairs = [(q, c["text"]) for c in candidates]
scores = r.reranker.model.predict(pairs, batch_size=4, show_progress_bar=False)

scored_candidates = []
for passage, score in zip(candidates, scores):
    result = passage.copy()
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
        "assistant professor" in passage_text_lower or
        "associate professor" in passage_text_lower or
        "professor / principal" in passage_text_lower or
        "principal (college of nursing)" in passage_text_lower or
        "career role: assistant professor" in passage_text_lower or
        "career role: professor" in passage_text_lower or
        "career role: nursing tutor" in passage_text_lower
    )

    is_hospital_job_record = (
        "norcet" in passage_text_lower or
        "career role: nursing officer" in passage_text_lower
    )

    penalized_faculty = False
    if admission_or_course_question and not is_faculty_query:
        if is_faculty_record:
            adjusted_score -= 0.50
            penalized_faculty = True

    result["raw_score"] = raw_score
    result["adjusted_score"] = adjusted_score
    result["passage_qualification"] = passage_qualification
    result["is_faculty_record"] = is_faculty_record
    result["penalized_faculty"] = penalized_faculty
    scored_candidates.append(result)

scored_candidates.sort(key=lambda x: x["adjusted_score"], reverse=True)

print("\n--- TOP 10 CANDIDATES AFTER RERANKING ---")
for idx, res in enumerate(scored_candidates[:10], 1):
    print(f"Rank {idx}: [{res['id']}] (Raw: {res['raw_score']:.4f}, Adj: {res['adjusted_score']:.4f})")
    print(f"  Source: {res['metadata'].get('source_file')}")
    print(f"  Passage Qual: {res['passage_qualification']}, IsFaculty: {res['is_faculty_record']}, PenalizedFaculty: {res['penalized_faculty']}")
    print(f"  Snippet: {res['text'][:140].replace(chr(10), ' ')}")


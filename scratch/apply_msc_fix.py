import re

# 1. Update retriever.py
with open('retriever.py', 'r', encoding='utf-8') as f:
    retriever_code = f.read()

retriever_target = """        # Admission eligibility queries (Phase 12.3.2)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")"""

retriever_replacement = """        # Admission eligibility queries (Phase 12.3.2)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            if any(w in q_lower for w in ["m.sc", "msc", "master", "postgraduate"]):
                expansions.append("admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks")
            else:
                expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")"""

retriever_target_norm = retriever_target.replace("\r\n", "\n")
retriever_code_norm = retriever_code.replace("\r\n", "\n")

if retriever_target_norm in retriever_code_norm:
    retriever_code_norm = retriever_code_norm.replace(retriever_target_norm, retriever_replacement.replace("\r\n", "\n"), 1)
    # restore CRLF
    with open('retriever.py', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(retriever_code_norm)
    print("retriever.py updated successfully!")
else:
    print("WARNING: retriever_target not found!")

# 2. Update reranker.py
with open('reranker.py', 'r', encoding='utf-8') as f:
    reranker_code = f.read()

reranker_target = """            # Admission Intent Filtering:
            # Penalize faculty recruitment records and hospital recruitment notices when asking about course admission or course overview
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

            if admission_or_course_question and not is_faculty_query:
                if is_faculty_record:
                    adjusted_score -= 0.50"""

reranker_replacement = """            # Admission Intent Filtering:
            # Penalize faculty recruitment records and hospital recruitment notices when asking about course admission or course overview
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
                "principal (college of nursing)" in passage_text_lower or
                "assistant professor" in passage_text_lower or
                "associate professor" in passage_text_lower or
                "vice-principal" in passage_text_lower or
                "teaching experience" in passage_text_lower
            )

            is_phd_record = (
                "phd" in passage_text_lower or
                "doctoral" in passage_text_lower or
                "cr-003" in str(passage.get("id", "")).lower()
            )

            is_hospital_job_record = (
                "norcet" in passage_text_lower or
                "career role: nursing officer" in passage_text_lower
            )

            if admission_or_course_question and not is_faculty_query:
                if is_faculty_record:
                    adjusted_score -= 2.50
                if is_phd_record and target != "PhD Nursing":
                    adjusted_score -= 2.50"""

reranker_target_norm = reranker_target.replace("\r\n", "\n")
reranker_code_norm = reranker_code.replace("\r\n", "\n")

if reranker_target_norm in reranker_code_norm:
    reranker_code_norm = reranker_code_norm.replace(reranker_target_norm, reranker_replacement.replace("\r\n", "\n"), 1)
    with open('reranker.py', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(reranker_code_norm)
    print("reranker.py updated successfully!")
else:
    print("WARNING: reranker_target not found!")


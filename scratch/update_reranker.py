import re
from pathlib import Path

reranker_path = Path("reranker.py")
content = reranker_path.read_text(encoding="utf-8")

# 1. Update get_passage_qualification to match Qualification, Programme, Higher Study, Course
target_qual_block = """        match = re.search(
            r"(?im)^\s*Qualification\s*:\s*(.+?)\s*$",
            text
        )

        if not match:
            return None

        value = match.group(1).strip().lower()

        if "general nursing and midwifery" in value or re.search(
            r"\\bgnm\\b", value
        ):
            return "GNM"

        if "post basic" in value and (
            "b.sc" in value or "bsc" in value or "bachelor" in value
        ):
            return "Post Basic B.Sc Nursing"

        if re.search(r"\\bm\\.?\\s*sc\\b|\\bmsc\\b", value):
            return "M.Sc Nursing"

        if re.search(r"\\bb\\.?\\s*sc\\b|\\bbsc\\b", value):
            return "B.Sc Nursing"

        if "auxiliary nurse midwife" in value or re.search(
            r"\\banm\\b", value
        ):
            return "ANM"

        if re.search(r"\\bph\\.?\\s*d\\b|\\bphd\\b", value):
            return "PhD Nursing"

        return None"""

new_qual_block = """        match = re.search(
            r"(?im)^\s*(?:Qualification|Programme|Higher Study|Course)\s*:\s*(.+?)\s*$",
            text
        )

        if not match:
            return None

        value = match.group(1).strip().lower()

        if "post basic" in value and (
            "b.sc" in value or "bsc" in value or "bachelor" in value or "nursing" in value
        ):
            return "Post Basic B.Sc Nursing"

        if "general nursing and midwifery" in value or re.search(
            r"\\bgnm\\b|\\bdgnm\\b", value
        ):
            return "GNM"

        if re.search(r"\\bm\\.?\\s*sc\\b|\\bmsc\\b|master of science", value):
            return "M.Sc Nursing"

        if re.search(r"\\bb\\.?\\s*sc\\b|\\bbsc\\b|bachelor of science", value):
            return "B.Sc Nursing"

        if "auxiliary nurse midwife" in value or re.search(
            r"\\banm\\b", value
        ):
            return "ANM"

        if re.search(r"\\bph\\.?\\s*d\\b|\\bphd\\b|doctoral", value):
            return "PhD Nursing"

        return None"""

assert target_qual_block in content, "target_qual_block not found in reranker.py"
content = content.replace(target_qual_block, new_qual_block)

# 2. Update rerank method with admission intent filtering and arts quota boost
target_rerank_loop = """        target = self.get_target_qualification(question)
        question_lower = question.lower()

        career_question = any(
            word in question_lower
            for word in [
                "career", "job", "jobs", "employment",
                "work", "வேலை"
            ]
        )

        ranked_results = []

        for passage, score in zip(passages, scores):
            result = passage.copy()
            raw_score = float(score)
            adjusted_score = raw_score

            metadata = passage.get("metadata") or {}
            passage_qualification = self.get_passage_qualification(
                passage["text"], metadata=metadata
            )

            course_meta = str(metadata.get("course") or metadata.get("qualification_title") or metadata.get("qualification_code") or "").lower()
            
            if target:
                target_lower = target.lower()
                if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                    adjusted_score += 0.25
                elif passage_qualification is not None and passage_qualification != target:
                    # Cross-course contamination penalty (e.g. M.Sc passage on a B.Sc query)
                    adjusted_score -= 0.35

            # Subtle domain alignment for career queries
            record_type = str(
                metadata.get("record_type", "")
            ).lower()

            if career_question and record_type in ["career", "jobs", "qualification_pathway", "clinical_specialization"]:
                adjusted_score += 0.10

            result["reranker_score"] = raw_score
            result["adjusted_score"] = adjusted_score
            result["passage_qualification"] = passage_qualification

            ranked_results.append(result)"""

new_rerank_loop = """        target = self.get_target_qualification(question)
        question_lower = question.lower()

        is_faculty_query = any(w in question_lower for w in [
            "assistant professor", "associate professor", "professor", "principal", "vice principal", "lecturer", "tutor"
        ])
        is_norcet_query = any(w in question_lower for w in [
            "norcet", "aiims"
        ])
        career_question = any(
            word in question_lower
            for word in [
                "career", "job", "jobs", "employment",
                "work", "salary", "stipend", "opportunity", "opportunities",
                "scope", "roles", "role", "recruit", "hiring", "vacancy", "vacancies", "வேலை"
            ]
        ) or is_faculty_query or is_norcet_query

        admission_or_course_question = any(
            word in question_lower
            for word in [
                "eligibility", "eligible", "admission", "requirements to join",
                "requirements to study", "apply for", "qualifying examination",
                "qualifying exam", "how to join", "how to apply", "entrance exam",
                "admission criteria", "cutoff", "cut-off", "seat quota",
                "can an arts", "can a boy", "can a male", "can an", "can a",
                "what is", "explain"
            ]
        )

        is_arts_query = any(w in question_lower for w in [
            "art", "arts", "commerce", "humanities", "stream", "vocational"
        ])

        ranked_results = []

        for passage, score in zip(passages, scores):
            result = passage.copy()
            raw_score = float(score)
            adjusted_score = raw_score

            metadata = passage.get("metadata") or {}
            passage_text = passage.get("text", "")
            passage_text_lower = passage_text.lower()
            passage_qualification = self.get_passage_qualification(
                passage_text, metadata=metadata
            )

            course_meta = str(metadata.get("course") or metadata.get("qualification_title") or metadata.get("qualification_code") or "").lower()
            
            if target:
                target_lower = target.lower()
                if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                    adjusted_score += 0.25
                elif passage_qualification is not None and passage_qualification != target:
                    # Cross-course contamination penalty (e.g. M.Sc passage on a B.Sc query)
                    adjusted_score -= 0.35

            # Admission Intent Filtering:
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
                    adjusted_score -= 0.50

            if admission_or_course_question and not is_norcet_query and not career_question:
                if is_hospital_job_record:
                    adjusted_score -= 0.40

            # Subtle domain alignment for career queries
            record_type = str(
                metadata.get("record_type", "")
            ).lower()

            if career_question and record_type in ["career", "jobs", "qualification_pathway", "clinical_specialization"]:
                adjusted_score += 0.10

            # Arts/Commerce quota boost for GNM stream queries
            if is_arts_query and ("10% of seats" in passage_text_lower or "10% seat subject group" in passage_text_lower):
                adjusted_score += 3.5

            result["reranker_score"] = raw_score
            result["adjusted_score"] = adjusted_score
            result["passage_qualification"] = passage_qualification

            ranked_results.append(result)"""

assert target_rerank_loop in content, "target_rerank_loop not found in reranker.py"
content = content.replace(target_rerank_loop, new_rerank_loop)

reranker_path.write_text(content, encoding="utf-8")
print("Successfully updated reranker.py!")

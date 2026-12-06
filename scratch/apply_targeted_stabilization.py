import re

print("=== STARTING TARGETED STABILIZATION UPDATE ===")

# -------------------------------------------------------------
# 1. UPDATE retriever.py
# -------------------------------------------------------------
with open("retriever.py", "r", encoding="utf-8") as f:
    retriever_code = f.read()

# Query expansion updates
retriever_target = """        # Admission eligibility queries (Phase 12.3.2)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            if any(w in q_lower for w in ["m.sc", "msc", "master", "postgraduate"]):
                expansions.append("admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks")
            else:
                expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")"""

retriever_replacement = """        # ANM targeted query expansion
        if any(w in q_lower for w in ["anm", "auxiliary nurse"]):
            expansions.append("Auxiliary Nurse Midwife ANM 2 years two academic years diploma female maternal child health")

        # Admission eligibility queries (Phase 12.3.2 & Targeted Stabilization)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            if any(w in q_lower for w in ["anm", "auxiliary nurse"]):
                expansions.append("admission eligibility criteria ANM 10+2 English minimum 40% aggregate marks age 17 35 female only")
            elif any(w in q_lower for w in ["post basic", "pb b.sc", "pbbsc", "p.b. b.sc"]):
                expansions.append("admission eligibility criteria Post Basic B.Sc Nursing Diploma in General Nursing and Midwifery GNM Registered Nurse Registered Midwife RN RM State Nursing Council direct admission")
            elif any(w in q_lower for w in ["m.sc", "msc", "master", "postgraduate"]):
                expansions.append("admission eligibility criteria B.Sc. Nursing Degree Post Basic B.Sc RN RM registration clinical experience minimum 55% marks")
            else:
                expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

        # M.Sc seat queries targeted expansion
        if any(w in q_lower for w in ["m.sc", "msc", "master"]) and any(w in q_lower for w in ["seat", "seats", "seat matrix", "vacancies", "vacancy"]):
            expansions.append("M.Sc Nursing seat matrix speciality-wise counselling Selection Committee DMER affiliated nursing institutions")"""

retriever_target_norm = retriever_target.replace("\r\n", "\n")
retriever_replacement_norm = retriever_replacement.replace("\r\n", "\n")
retriever_code_norm = retriever_code.replace("\r\n", "\n")

if retriever_target_norm in retriever_code_norm:
    retriever_code_norm = retriever_code_norm.replace(retriever_target_norm, retriever_replacement_norm, 1)
    with open("retriever.py", "w", encoding="utf-8", newline="\r\n") as f:
        f.write(retriever_code_norm)
    print("SUCCESS: retriever.py updated with targeted expansions")
else:
    print("WARNING: retriever_target not found in retriever.py")


# -------------------------------------------------------------
# 2. UPDATE reranker.py
# -------------------------------------------------------------
with open("reranker.py", "r", encoding="utf-8") as f:
    reranker_code = f.read()

# Update 2a: Pattern for ANM in get_target_qualification
reranker_target_anm_pat = """            (
                "ANM",
                r"\\banm\\b|auxiliary nurse midwife"
            ),"""
reranker_replace_anm_pat = """            (
                "ANM",
                r"\\banm\\b|auxiliary nurse"
            ),"""

# Update 2b: Passage qualification detection for ANM
reranker_target_pass_qual = """            if "anm" in src:
                return "ANM" """

# Update 2c: Isolation rules in rerank()
reranker_target_rerank = """            if target:
                target_lower = target.lower()
                if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                    adjusted_score += 0.25
                elif passage_qualification is not None and passage_qualification != target:
                    # Cross-course contamination penalty (e.g. M.Sc passage on a B.Sc query)
                    adjusted_score -= 0.35"""

reranker_replace_rerank = """            if target:
                target_lower = target.lower()
                if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                    adjusted_score += 0.25
                elif passage_qualification is not None and passage_qualification != target:
                    # Strengthened cross-course contamination penalty
                    if target == "ANM":
                        adjusted_score -= 3.00
                    elif target == "Post Basic B.Sc Nursing" and passage_qualification == "M.Sc Nursing":
                        adjusted_score -= 2.50
                    elif target == "M.Sc Nursing" and passage_qualification in ["B.Sc Nursing", "GNM"]:
                        adjusted_score -= 2.50
                    else:
                        adjusted_score -= 0.75

            # ANM Duration & Course Isolation:
            # If asking about ANM, penalize chunks describing 3-year or 4-year programmes (GNM/B.Sc)
            if target == "ANM" or "anm" in question_lower or "auxiliary nurse" in question_lower:
                if "three years" in passage_text_lower or "3 years" in passage_text_lower or "four-year" in passage_text_lower or "eight semesters" in passage_text_lower:
                    adjusted_score -= 3.50
                if "tn_dgnm" in str(passage.get("id", "")).lower() or "dgnm" in passage_text_lower:
                    adjusted_score -= 3.00
                if "obstetric and gynaecological nursing" in passage_text_lower and "auxiliary nurse" not in passage_text_lower:
                    adjusted_score -= 3.00

            # Military Nursing Service (MNS) Isolation:
            # Prevent Armed Forces / MNS female-only restriction from leaking into general civilian boy queries
            is_boy_query = any(w in question_lower for w in ["boy", "boys", "male", "men", "gender", "man"])
            is_military_query = any(w in question_lower for w in ["military", "army", "armed forces", "defence", "defense", "mns", "afmc"])
            if is_boy_query and not is_military_query:
                if (
                    "military nursing service" in passage_text_lower or
                    "afmc" in passage_text_lower or
                    "armed forces" in passage_text_lower or
                    "strict defence restriction" in passage_text_lower or
                    "mns" in passage_text_lower
                ):
                    adjusted_score -= 3.50

            # Post Basic B.Sc Admission Isolation:
            # Prevent M.Sc admission marks (55%) and 1-yr experience from leaking into Post Basic B.Sc entry queries
            is_pbbsc_query = any(w in question_lower for w in ["post basic", "pb b.sc", "pbbsc", "p.b. b.sc"])
            if is_pbbsc_query and admission_or_course_question and not ("m.sc" in question_lower or "msc" in question_lower):
                if "minimum 55% aggregate marks" in passage_text_lower or "cr-001_chunk_1" in str(passage.get("id", "")).lower():
                    adjusted_score -= 3.00

            # M.Sc Seat Matrix Query Isolation:
            # Prevent B.Sc 1:9 gender ratio and B.Sc college allotment tables from leaking into M.Sc seat queries
            is_msc_seat_query = any(w in question_lower for w in ["m.sc", "msc", "master"]) and any(w in question_lower for w in ["seat", "seats", "seat matrix", "vacancies", "vacancy"])
            if is_msc_seat_query:
                if (
                    "1:9" in passage_text_lower or
                    "1:9 men to women" in passage_text_lower or
                    "bsc_nursing_college_allotment" in str(passage.get("id", "")).lower() or
                    "bsc_nursing_r1_vacancy" in str(passage.get("id", "")).lower() or
                    "bsc_nursing_r2_vacancy" in str(passage.get("id", "")).lower() or
                    ("b.sc. nursing" in passage_text_lower and "m.sc" not in passage_text_lower)
                ):
                    adjusted_score -= 3.50"""

reranker_code_norm = reranker_code.replace("\r\n", "\n")
reranker_target_anm_pat_norm = reranker_target_anm_pat.replace("\r\n", "\n")
reranker_replace_anm_pat_norm = reranker_replace_anm_pat.replace("\r\n", "\n")
reranker_target_rerank_norm = reranker_target_rerank.replace("\r\n", "\n")
reranker_replace_rerank_norm = reranker_replace_rerank.replace("\r\n", "\n")

if reranker_target_anm_pat_norm in reranker_code_norm:
    reranker_code_norm = reranker_code_norm.replace(reranker_target_anm_pat_norm, reranker_replace_anm_pat_norm, 1)
    print("SUCCESS: reranker.py target qualification pattern updated for ANM")
else:
    print("WARNING: reranker_target_anm_pat not found")

if reranker_target_rerank_norm in reranker_code_norm:
    reranker_code_norm = reranker_code_norm.replace(reranker_target_rerank_norm, reranker_replace_rerank_norm, 1)
    print("SUCCESS: reranker.py isolation filters updated")
else:
    print("ERROR: reranker_target_rerank not found!")

with open("reranker.py", "w", encoding="utf-8", newline="\r\n") as f:
    f.write(reranker_code_norm)


# -------------------------------------------------------------
# 3. UPDATE llm.py
# -------------------------------------------------------------
with open("llm.py", "r", encoding="utf-8") as f:
    llm_code = f.read()

llm_code_norm = llm_code.replace("\r\n", "\n")

# Update Rule 13: Affirmative opening for B.Sc boy queries
llm_target_rule13 = (
    '    "13. Gender eligibility rules: Never assume or claim that nursing education or career roles are restricted to female students unless an applicable official regulation in the context explicitly establishes that restriction (such as the Military Nursing Service or ANM). In India and Tamil Nadu, male candidates are broadly eligible for B.Sc. Nursing and GNM. In Tamil Nadu, B.Sc. Nursing admissions maintain a 1:9 male-to-female seat ratio with male seats in Government Medical Colleges. Do not infer ineligibility solely from the absence of gender words in retrieved passages. Clearly distinguish universal eligibility from institution-specific policies (such as individual women-only colleges) and encourage students to verify target college prospectuses.\\n"'
)

llm_replace_rule13 = (
    '    "13. Gender eligibility rules: In India and Tamil Nadu, male candidates are broadly and fully eligible for B.Sc. Nursing and GNM. When asked if a boy or male candidate can study B.Sc. Nursing or nursing in India, begin the answer with an immediate and unambiguous affirmative: \'Yes, a boy can study B.Sc. Nursing in India.\' Under Indian Nursing Council (INC) national regulations, there is no gender bar for B.Sc. Nursing. Do not cite or introduce Military Nursing Service (MNS) defence restrictions unless the user specifically asks about the military, armed forces, or MNS. In Tamil Nadu, B.Sc. Nursing admissions maintain a 1:9 male-to-female seat ratio with male seats in Government Medical Colleges. Distinguish universal national eligibility from institution-specific policies (such as individual women-only colleges).\\n"'
)

# Update Rule 17: Post Basic B.Sc marks & experience
llm_target_rule17 = (
    '    "17. Post Basic B.Sc. Nursing Academic Admission vs. Hospital Recruitment: Post Basic B.Sc. Nursing is an undergraduate academic upgrade degree exclusively for candidates who have completed a Diploma in General Nursing and Midwifery (GNM) and are registered as RN/RM with the State Nursing Council. Under university admission regulations, candidates who completed GNM may enter Post Basic B.Sc. Nursing directly without mandatory hospital work experience. NEVER confuse academic admission into Post Basic B.Sc. Nursing with hospital recruitment notices (such as AIIMS NORCET, which requires GNM plus 2 years of experience in a 50-bedded hospital). Explain that Post Basic B.Sc is an academic degree upgrade, not a hospital job.\\n"'
)

llm_replace_rule17 = (
    '    "17. Post Basic B.Sc. Nursing Academic Admission: Post Basic B.Sc. Nursing is an undergraduate academic upgrade degree exclusively for candidates who have completed a Diploma in General Nursing and Midwifery (GNM) and are registered as RN/RM with the State Nursing Council. Under university admission regulations, GNM diploma holders enter Post Basic B.Sc. Nursing directly without requiring 55% aggregate marks (which is an M.Sc requirement) and without mandatory clinical hospital experience. Never demand 55% marks or 1 year of work experience for admission into Post Basic B.Sc. Nursing; those criteria apply strictly to M.Sc. Nursing. Explain that Post Basic B.Sc is an academic degree upgrade, not a hospital job.\\n"'
)

# Add Rule 22 and 23
llm_target_rules_end = (
    '    "21. Faculty Recruitment Qualifications: When answering questions about qualifications for collegiate nursing faculty positions (such as Assistant Professor / Lecturer, Associate Professor, or Professor / Principal), the mandatory educational qualification is a postgraduate Master\'s degree in Nursing (M.Sc Nursing), NOT merely a Bachelor\'s degree. For Assistant Professor / Lecturer, the requirement is M.Sc (Nursing) with a minimum of 3 years teaching experience (Ph.D. in Nursing is desirable). Never state that a Bachelor\'s degree (B.Sc Nursing) alone is sufficient for an Assistant Professor or collegiate teaching faculty post."\n)'
)

llm_replace_rules_end = (
    '    "21. Faculty Recruitment Qualifications: When answering questions about qualifications for collegiate nursing faculty positions (such as Assistant Professor / Lecturer, Associate Professor, or Professor / Principal), the mandatory educational qualification is a postgraduate Master\'s degree in Nursing (M.Sc Nursing), NOT merely a Bachelor\'s degree. For Assistant Professor / Lecturer, the requirement is M.Sc (Nursing) with a minimum of 3 years teaching experience (Ph.D. in Nursing is desirable). Never state that a Bachelor\'s degree (B.Sc Nursing) alone is sufficient for an Assistant Professor or collegiate teaching faculty post.\\n"\n'
    '    "22. Auxiliary Nurse Midwife (ANM) Regulations: Auxiliary Nurse Midwifery (ANM) is strictly a 2-year diploma programme under the Indian Nursing Council (INC). Never state or imply that ANM is 3 years or 4 years. Admission is strictly restricted to female candidates only (minimum age 17 years, maximum age 35 years, passed 10+2 in Arts, Science, or Commerce with English with minimum 40% aggregate marks). Never confuse ANM duration or eligibility with GNM (3 years) or B.Sc. Nursing (4 years / 8 semesters).\\n"\n'
    '    "23. M.Sc. Nursing Seat Matrix and Quotas: Never apply or generalize the B.Sc. Nursing 1:9 (10% male, 90% female) seat ratio or B.Sc. vacancy tables to M.Sc. Nursing. In Tamil Nadu and across India, M.Sc. Nursing seats in Government Medical Colleges are distributed speciality-wise (such as Medical-Surgical, Paediatric, Obstetrics & Gynaecology, Community Health, and Psychiatric Nursing) through separate post-graduate counselling notifications. If the exact government college seat counts or speciality breakdowns are not detailed in the supplied context, explicitly state that the specific total seat matrix for M.Sc. Nursing is not detailed in the available official records, and advise the student to refer to the Selection Committee DMER postgraduate prospectus."\n)'
)

if llm_target_rule13 in llm_code_norm:
    llm_code_norm = llm_code_norm.replace(llm_target_rule13, llm_replace_rule13, 1)
    print("SUCCESS: llm.py Rule 13 updated with affirmative opening")
else:
    print("ERROR: llm_target_rule13 not found!")

if llm_target_rule17 in llm_code_norm:
    llm_code_norm = llm_code_norm.replace(llm_target_rule17, llm_replace_rule17, 1)
    print("SUCCESS: llm.py Rule 17 updated with Post Basic B.Sc marks separation")
else:
    print("ERROR: llm_target_rule17 not found!")

if llm_target_rules_end in llm_code_norm:
    llm_code_norm = llm_code_norm.replace(llm_target_rules_end, llm_replace_rules_end, 1)
    print("SUCCESS: llm.py Rules 22 & 23 added")
else:
    print("ERROR: llm_target_rules_end not found!")

with open("llm.py", "w", encoding="utf-8", newline="\r\n") as f:
    f.write(llm_code_norm)

print("=== TARGETED STABILIZATION UPDATE COMPLETE ===")

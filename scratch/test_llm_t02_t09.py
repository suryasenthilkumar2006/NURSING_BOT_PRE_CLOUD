import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm import _call_ollama, NURSING_SYSTEM_INSTRUCTIONS

# Test 1: T02 Context
context_t02 = """[Source 1: TN_DGNM_2026_27_RAG_Knowledge_Base.json]
Document: Tamil Nadu DGNM 2026–2027 PDF-Only Extracted Student & Admission Document
Title: 10% seat subject group
Category: eligibility
Keywords: DGNM, Tamil Nadu, 2026-2027, 10% seat subject group
Source: {'file_name': 'TN_DGNM_2026_27_PDF_Extracted_Student_Admission_Document.docx', 'section': '4. Eligibility', 'table_number': 4, 'row_number': 9, 'page_number': '8'}

Content:
10% seat subject group: Subject not specified in items (i) and (ii) above (p. 8).

[Source 2: TN_DGNM_2026_27_RAG_Knowledge_Base.json]
Document: Tamil Nadu DGNM 2026–2027 PDF-Only Extracted Student & Admission Document
Title: 25% seat subject group
Category: eligibility
Keywords: DGNM, Tamil Nadu, 2026-2027, 25% seat subject group
Source: {'file_name': 'TN_DGNM_2026_27_PDF_Extracted_Student_Admission_Document.docx', 'section': '4. Eligibility', 'table_number': 4, 'row_number': 8, 'page_number': '8'}

Content:
25% seat subject group: Vocational Nursing; OR Foundation Science as Vocational subject (p. 8).

[Source 3: gender_eligibility_regulations.json]
Document: Authoritative Gender Eligibility Regulations
Topic: General Nursing and Midwifery (GNM) Gender Eligibility — National Guidelines (India)
Programme: Diploma in General Nursing and Midwifery (GNM 3-Year Course)
Jurisdiction: India
Issuing Authority: Indian Nursing Council (INC)
Gender Eligibility: Both Male and Female candidates are eligible under national guidelines; subject to state council rules
Eligibility Statement: Under the national guidelines of the Indian Nursing Council (INC), the General Nursing and Midwifery (GNM) 3-year diploma course is open to both male and female candidates. Male candidates who pass 10+2 with English and a minimum of 40% marks (Science, Arts, or Commerce) from a recognized board are eligible to apply.
Applicable Academic Year: Current (2026-2027)"""

# Test 2: T09 Context
context_t09 = """[Source 1: india_career_pathways.json]
Indian Qualification & Licensure Pathway:
- Undergraduate: B.Sc Nursing (4-year degree) or GNM (3-year diploma) from an INC-recognized institution.
- Postgraduate Specialization: M.Sc Nursing (Psychiatric and Mental Health Nursing) or Post Basic Specialty Diploma recognized by INC and Tamil Nadu Dr. M.G.R. Medical University.
- Council Registration: Mandatory active RN/RM registration with Tamil Nadu Nurses and Midwives Council (TNNMC) or respective State Nursing Council.
- Clinical Experience: Minimum 1 year of bedside clinical experience in designated specialty ward or intensive care unit.

[Source 2: TN_MSc_Nursing_2026_27_RAG_Knowledge_Base.json]
Document: M.Sc Post Graduate Degree in Nursing — PDF-Only Extraction
Field: Eligibility | PDF-only extraction: B.Sc. Nursing Degree of this University or any other University accepted as equivalent; registration with the State Registration Council of Nursing and Midwifery; one year of experience after registration for B.Sc. Nursing graduates; minimum one year of work experience prior or after Post Basic B.Sc Nursing; specified male-candidate Midwifery provision; medical fitness certificate. (p. 6)

[Source 3: india_higher_education.json]
Higher Study: Post Basic B.Sc Nursing
Role Description: Two-year degree programme that upgrades GNM-qualified registered nurses to a B.Sc level qualification.
Workplace: Programme: Education -> University/College of Nursing -> Post Basic B.Sc student
Qualification Required: Diploma in General Nursing and Midwifery (GNM) from an INC-recognised institution
Registration Required: Registered Nurse and Registered Midwife with a State Nursing Council"""

# Updated prompt instructions with explicit Rule 19 (affirmative) and Rule 20
enhanced_instructions = (
    NURSING_SYSTEM_INSTRUCTIONS + "\n"
    "20. GNM to M.Sc. Nursing Pathway: When asked whether a GNM graduate can apply for M.Sc. Nursing, clearly state that a candidate holding only a Diploma in General Nursing and Midwifery (GNM) CANNOT apply directly to M.Sc. Nursing. M.Sc. Nursing is a postgraduate Master's degree that strictly requires a recognized Bachelor's degree (Basic B.Sc. Nursing or Post Basic B.Sc. Nursing) with a minimum of 55% aggregate marks, active RN/RM registration with the State Nursing Council, and at least 1 year of work/clinical experience. A GNM diploma holder must FIRST complete Post Basic B.Sc. Nursing (a 2-year undergraduate degree upgrade programme) to obtain a bachelor's degree before becoming eligible for M.Sc. Nursing."
)
# Update Rule 19 to be purely affirmative
enhanced_instructions = enhanced_instructions.replace(
    "Never claim that Arts students cannot apply for GNM in Tamil Nadu; clearly explain the 10% seat allocation and 40% aggregate mark requirement.",
    "When asked if an Arts student can apply for GNM in Tamil Nadu, always answer YES: state clearly and affirmatively that Arts students ARE eligible to apply under the official 10% seat quota (for subjects not specified in science or vocational streams) with a minimum of 40% aggregate marks in 10+2."
)

prompt_t02 = f"""{enhanced_instructions}

CONTEXT:
{context_t02}

QUESTION:
Can an Arts student apply for GNM in Tamil Nadu?

ANSWER:
"""

prompt_t09 = f"""{enhanced_instructions}

CONTEXT:
{context_t09}

QUESTION:
Can a GNM graduate apply for M.Sc Nursing?

ANSWER:
"""

print("Testing T02 generation with Ollama...")
ans_t02, tel_t02 = _call_ollama(prompt_t02)
print("=" * 60)
print("ANSWER T02:\n", ans_t02)

print("\nTesting T09 generation with Ollama...")
ans_t09, tel_t09 = _call_ollama(prompt_t09)
print("=" * 60)
print("ANSWER T09:\n", ans_t09)


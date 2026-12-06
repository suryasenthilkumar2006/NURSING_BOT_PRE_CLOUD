import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm import _call_ollama, NURSING_SYSTEM_INSTRUCTIONS

context_t07 = """[Source 1: india_higher_education.json]
Higher Study: B.Sc Nursing
Specialization: Clinical-trial research
Career Area: Research - Government (project)
Career Role: Research Nurse (NIHR-funded trials), AIIMS Rishikesh
Role Description: Not verified from an authoritative source.
Workplace: Research -> Medical institute -> Research Nurse
Qualification Required: BSc Nursing from a nursing college

[Source 2: gender_eligibility_regulations.json]
Document: Authoritative Gender Eligibility Regulations
Topic: B.Sc. Nursing Gender Eligibility — National Regulations (India)
Programme: B.Sc. Nursing (Basic B.Sc. Nursing 4-Year Degree Course)
Jurisdiction: India
Issuing Authority: Indian Nursing Council (INC)
Eligibility Statement: All academic eligibility conditions (10+2 passed with Physics, Chemistry, Biology and English with minimum 45% aggregate marks for general category and 40% for SC/ST/OBC) apply equally.

[Source 3: TN_DGNM_2026_27_RAG_Knowledge_Base.json]
Document: Tamil Nadu DGNM 2026–2027 PDF-Only Extracted Student & Admission Document
Title: 10% seat subject group
Content: 10% seat subject group: Subject not specified in items (i) and (ii) above (p. 8)."""

test_instructions = NURSING_SYSTEM_INSTRUCTIONS

# Replace Rule 19 with structured (a) and (b)
rule19_clean = (
    "19. Arts and Non-Science Stream Eligibility (GNM vs B.Sc. Nursing):\n"
    "   (a) For B.Sc. Nursing: Arts and Commerce students CANNOT apply. 10+2 with Physics, Chemistry, Biology (PCB) and English is strictly mandatory. If asked whether an Arts student can apply for B.Sc. Nursing, answer NO.\n"
    "   (b) For GNM (Diploma in General Nursing and Midwifery): Arts and Commerce students CAN apply. Under Indian Nursing Council norms, students with 10+2 in Arts, Commerce, or Science (minimum 40% marks) are eligible. In Tamil Nadu, DGNM regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups. If asked whether an Arts student can apply for GNM in Tamil Nadu, answer YES under the 10% seat quota."
)

import re
test_instructions = re.sub(r'19\. Arts and Non-Science Stream Eligibility.+?(?=\n\s*20|\Z)', rule19_clean, test_instructions, flags=re.DOTALL)

prompt_t07 = f"""{test_instructions}

CONTEXT:
{context_t07}

QUESTION:
Can an Arts student apply for B.Sc Nursing?

ANSWER:
"""

prompt_t02 = f"""{test_instructions}

CONTEXT:
{context_t07}

QUESTION:
Can an Arts student apply for GNM in Tamil Nadu?

ANSWER:
"""

print("Testing T07 with structured rule...")
ans7, _ = _call_ollama(prompt_t07)
print("ANSWER T07:\n", ans7)

print("\nTesting T02 with structured rule...")
ans2, _ = _call_ollama(prompt_t02)
print("ANSWER T02:\n", ans2)


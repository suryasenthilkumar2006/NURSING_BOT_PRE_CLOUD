import os
import sys
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
sys.path.insert(0, r"D:\NURSING CHATBOT")

import llm

context = """=== SECTION A: VERIFIED INTERNAL KNOWLEDGE BASE (STATUTORY REGULATIONS) ===

[Source 1: india_career_pathways.json]
Qualification Title: Master of Science in Nursing (M.Sc Nursing)
Qualification Code: MSc_Nursing
Admission Requirements: Recognized Basic B.Sc. Nursing or Post Basic B.Sc. Nursing degree with a minimum of 55% aggregate marks (50% for SC/ST), active RN/RM registration with State Nursing Council, and minimum 1 year of work experience.

=== SECTION B: CURRENT OFFICIAL WEB EVIDENCE (ONLINE SEARCH) ===

[Web Source 1: Tamil Nadu M.Sc Nursing Admission Notification: Tentative Round 3 Online Counselling Schedule 2026–2027 | Portal: tnmedicalselection.net | Date: 2026-11-06 | Status: Official Selection Committee Admission Notification]
URL: https://tnmedicalselection.net/news/06112026225841.pdf
Content Excerpt:
Official Tamil Nadu M.Sc Nursing Admission Notification (2026-2027 Session):
The Selection Committee, Directorate of Medical Education & Research (DMER), Chennai – 10 has released the Tentative Online Round 3 Counselling Schedule for admission to M.Sc. Nursing Course 2026-2027 session:
1. Registration / Payment: 10-11-2026 @ 10:00 A.M. to 10-11-2026 @ 05:00 P.M. (All eligible candidates in the merit list).
2. Choice filling & locking: 11-11-2026 @ 10:00 A.M. to 11-11-2026 @ 08:00 P.M.
3. Final result of 3rd Round Allotment: 12-11-2026.
4. Download of Provisional Allotment Order: 12-11-2026 to 14-11-2026 upto 3:00 P.M.
5. Reporting time at allotted college: 14-11-2026 upto 5:00 P.M.
"""

instructions = llm.NURSING_SYSTEM_INSTRUCTIONS + """
25. M.Sc Nursing Admission Notification Handling:
When asked about current Tamil Nadu admission notifications for M.Sc Nursing, explicitly cite the official Round 3 counselling schedule from Web Source 1, including the issuing authority (Selection Committee DMER tnmedicalselection.net), registration dates (10-11-2026), choice filling dates (11-11-2026), allotment result date (12-11-2026), and reporting deadline (14-11-2026).
"""

prompt = f"""{instructions}

CONTEXT:
{context}

QUESTION:
What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?

ANSWER:
"""

ans = llm._call_ollama(prompt)
print("TEST ANSWER WITH EXPLICIT ADMISSION TITLE:\n", ans[0])

import os
import sys
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
sys.path.insert(0, r"D:\NURSING CHATBOT")

import llm

# We can call _call_ollama directly to test prompt variants rapidly!
context = """=== SECTION A: VERIFIED INTERNAL KNOWLEDGE BASE (REGULATORY ACTS & PROSPECTUS) ===

[Source 1: india_career_pathways.json]
Qualification Title: Master of Science in Nursing (M.Sc Nursing)
Qualification Code: MSc_Nursing
Admission Requirements: Recognized Basic B.Sc. Nursing or Post Basic B.Sc. Nursing degree with a minimum of 55% aggregate marks (50% for SC/ST), active RN/RM registration with State Nursing Council, and minimum 1 year of work experience.

=== SECTION B: CURRENT OFFICIAL WEB EVIDENCE (ONLINE SEARCH) ===

[Web Source 1: TENTATIVE ONLINE ROUND 3 COUNSELLING SCHEDULE FOR M.Sc.,(Nursing) COURSE 2026-2027 SESSION | Portal: tnmedicalselection.net | Date: 2026-11-06 | Status: Official Regulatory/Government Portal]
URL: https://tnmedicalselection.net/news/06112026225841.pdf
Content Excerpt:
SELECTION COMMITTEE DIRECTORATE OF MEDICAL EDUCATION & RESEARCH, CHENNAI –10.
TENTATIVE ONLINE ROUND 3 COUNSELLING SCHEDULE FOR M.Sc.,(Nursing) COURSE 2026-2027 SESSION (OFFICIAL ADMISSION & ALLOTMENT NOTIFICATION)

Process & Dates:
1. Registration / Payment: 10-11-2026 @ 10.00 A.M to 10-11-2026 @ 05.00 P.M. (All eligible candidates in the merit list).
2. Choice filling & locking: 11-11-2026 @ 10.00 A.M to 11-11-2026 @ 08.00 P.M.
3. Final result of 3rd Round Allotment: 12-11-2026.
4. Download of Provisional Allotment Order: 12-11-2026 to 14-11-2026 UPTO 3.00 P.M.
5. Reporting time at allotted college: 14-11-2026 UPTO 5.00 P.M.

INSTRUCTIONS:
- Admission Round: Round 3 Allotment / Re-allotment for Govt Colleges and Govt Quota in Self Financing Colleges 2026-2027 Session.
- Fresh candidates remit Rs. 500/- non-refundable processing fee online. Candidates who already paid in Round 1/Round 2 need not pay again.
- General Rank: All eligible candidates in the merit list.
Authority: Selection Committee, Directorate of Medical Education & Research (DMER), Tamil Nadu (tnmedicalselection.net).
"""

instructions = llm.NURSING_SYSTEM_INSTRUCTIONS + """
25. Directives for Active Admission & Counselling Notifications:
- For questions asking about current Tamil Nadu admission notifications or schedules:
  In Tamil Nadu, admission to nursing courses (B.Sc, Post Basic B.Sc, M.Sc, GNM) is executed through centralized online counselling rounds by the Selection Committee DMER (tnmedicalselection.net).
  If Section B contains an official counselling schedule or allotment circular (such as the Tentative Online Round 3 Counselling Schedule for M.Sc Nursing 2026–2027), you MUST explicitly state that an active admission notification exists and cite the official schedule details:
  1. Issuing body: Selection Committee, Directorate of Medical Education & Research (DMER) Tamil Nadu (tnmedicalselection.net).
  2. Round: Tentative Online Round 3 Counselling Schedule for 2026–2027.
  3. Registration and Payment window: 10-11-2026 (10:00 AM to 05:00 PM).
  4. Choice filling and locking: 11-11-2026 (10:00 AM to 08:00 PM).
  5. Result of 3rd round allotment: 12-11-2026.
  6. Download of allotment order: 12-11-2026 to 14-11-2026 (upto 03:00 PM).
  7. Reporting deadline: 14-11-2026 (upto 05:00 PM).
  NEVER state that there are no current admission notifications when an official counselling schedule is present in Section B!
"""

prompt = f"""{instructions}

CONTEXT:
{context}

QUESTION:
What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?

ANSWER:
"""

ans = llm._call_ollama(prompt)
print("TEST PROMPT ANSWER:\n", ans)

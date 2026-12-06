import os
import sys
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
sys.path.insert(0, r"D:\NURSING CHATBOT")

import llm
from retriever import KnowledgeBaseRetriever

retriever = KnowledgeBaseRetriever(backend="chroma")

# PDF text for B.Sc Stray Round
bsc_stray_pdf_text = """
SELECTION COMMITTEE DIRECTORATE OF MEDICAL EDUCATION & RESEARCH, CHENNAI –10.
TENTATIVE STRAY ROUND ONLINE COUNSELLING SCHEDULE FOR B SC NURSING (GOVT & SELF FINANCING COLLEGES), ALLIED & HEALTHCARE UG DEGREE COURSES (ONLY GOVT COLLEGES EXCEPT B.P.T & B.O.T COURSE) ALLOTTMENT FOR GOVERNMENT SEATS IN GOVERNMENT COLLEGES & GOVERNMENT QUOTA SEATS IN SELF-FINANCING COLLEGES (NO REALLOTMENT) 2026-2027 SESSION

INSTRUCTIONS:
1. The Candidates who are not holding any seats are only eligible to participate in this online counselling. (No Re-allotment).
2. Processing fee: Rs. 250/- non-refundable online. Candidates who already registered/paid need not pay again.

SCHEDULE:
Round: STRAY VACANCY ROUND (Online)
Process: Registration / Payment, Choice Filling & Locking
From Date & Time: 09-11-2026 @ 10:00 A.M.
To Date & Time: 10-11-2026 @ 05:00 P.M.
Rank / Marks: FROM GR 1 TO GR 65475 (TOTAL MARK: FROM 200.00 TO 75.50)
Declaration of Result: 11-11-2026
Download of Provisional Allotment Order: 11-11-2026 till 15-11-2026 03.00 P.M.
Reporting Date & Time: On or Before 15-11-2026 upto 05.00 P.M.
Authority: Selection Committee, Directorate of Medical Education & Research (DMER), Tamil Nadu (tnmedicalselection.net).
"""

# PDF text for M.Sc Round 3
msc_r3_pdf_text = """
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

# Text for TN Staff Nurse Recruitment
nhm_mrb_text = """
NATIONAL HEALTH MISSION - TAMIL NADU (NHM-TN) / STATE HEALTH SOCIETY
Notification: Advt No. DIPR/02/DISPLAY/2026
Post Nature: Contractual / Temporary Staff Nurse (Temporary Scheme Post under District Health Society, NOT Permanent State Cadre)
Total Vacancies: 4,724 posts
Educational Qualification: Diploma in General Nursing and Midwifery (DGNM) OR B.Sc. Nursing from a recognized Institution.
Council Registration: Mandatory active registration with Tamil Nadu Nurses and Midwives Council (TNNMC).
Age Limit: Up to 50 years.
Monthly Honorarium: Rs. 21,000 per month.
Application Mode: Offline (submitted to the concerned District Health Society / Deputy Director of Health Services).
Application Deadline: 25-09-2026 (September 25, 2026) upto 05:00 PM.
DEADLINE STATUS: The application deadline (25.09.2026) has already passed and new applications are closed.

TAMIL NADU MEDICAL SERVICES RECRUITMENT BOARD (MRB) (mrb.tn.gov.in)
Permanent Recruitment: Notification No. 1/MRB/2026 for Nursing Assistant Grade II (999 vacancies, Level-1 Pay Matrix Rs. 15,700 - 58,100, application deadline passed on 08.02.2026).
Permanent Staff Nurse recruitment notifications for regular government hospital vacancies are conducted by MRB and published on mrb.tn.gov.in.
"""

web_bsc = [{
    "title": "TENTATIVE STRAY ROUND ONLINE COUNSELLING SCHEDULE FOR B SC NURSING 2026-2027",
    "url": "https://tnmedicalselection.net/news/06112026230235.pdf",
    "content": bsc_stray_pdf_text,
    "publication_date": "2026-11-06",
    "domain": "tnmedicalselection.net",
    "is_official": True,
    "category": "Official Selection Committee PDF Circular",
    "trust_rank": 1,
    "source_type": "web"
}]

web_msc = [{
    "title": "TENTATIVE ONLINE ROUND 3 COUNSELLING SCHEDULE FOR M.Sc.,(Nursing) COURSE 2026-2027 SESSION",
    "url": "https://tnmedicalselection.net/news/06112026225841.pdf",
    "content": msc_r3_pdf_text,
    "publication_date": "2026-11-06",
    "domain": "tnmedicalselection.net",
    "is_official": True,
    "category": "Official Selection Committee PDF Circular",
    "trust_rank": 1,
    "source_type": "web"
}]

web_rec = [{
    "title": "TN NHM Contractual Staff Nurse Recruitment & MRB Notifications",
    "url": "https://nhm.tn.gov.in",
    "content": nhm_mrb_text,
    "publication_date": "2026-09-12",
    "domain": "nhm.tn.gov.in",
    "is_official": True,
    "category": "Official Government Health Mission Notification",
    "trust_rank": 1,
    "source_type": "web"
}]

# Temporarily augment prompt instructions for testing
augmented_instructions = llm.NURSING_SYSTEM_INSTRUCTIONS + (
    "\n25. Strict Rules for Tamil Nadu Counselling, Admissions, and Recruitment:\n"
    "(a) Official Admission Notifications & Counselling Schedules: In Tamil Nadu, centralized admissions for B.Sc. Nursing, Post Basic B.Sc. Nursing, M.Sc. Nursing, and DGNM are conducted through online counselling rounds (Round 1, Round 2, Round 3, and Stray-Vacancy Round) by the Selection Committee, Directorate of Medical Education & Research (DMER) via tnmedicalselection.net. Any counselling schedule or allotment circular in Section B represents the official active admission notification for that academic session. You MUST describe the specific round (e.g. Tentative Stray Round for B.Sc Nursing, or Tentative Round 3 for M.Sc Nursing 2026–2027), registration and choice filling dates, result declaration date, and reporting deadline. NEVER state that there are no current admission notifications when an official counselling schedule for that course is present in Section B.\n"
    "(b) Passed Application Deadlines: If an application deadline in a recruitment or admission notice has already expired (such as September 25, 2026 for NHM Contractual Staff Nurse, or February 8, 2026 for MRB), you MUST explicitly state that the application deadline has already passed and new applications are closed.\n"
    "(c) Staff Nurse Recruitment Qualification & Nature: For Staff Nurse recruitments in Tamil Nadu (NHM), educational eligibility accepts Diploma in General Nursing and Midwifery (DGNM) OR B.Sc. Nursing, with active registration with the Tamil Nadu Nurses and Midwives Council (TNNMC). NEVER claim that a Bachelor's degree alone is required. Distinguish temporary/contractual posts under NHM District Health Society (consolidated pay Rs. 21,000/month) from permanent government cadre under MRB.\n"
    "(d) Official Portal Exclusivity: Only government and regulatory portals (tnmedicalselection.net, tnhealth.tn.gov.in, mrb.tn.gov.in, nhm.tn.gov.in, indiannursingcouncil.org, tamilnadunursingcouncil.com, .gov.in, .nic.in) are official sources. Never label Careers360, Shiksha, Adda247, FreeJobAlert, or any commercial/blog site as an official source. Outdated third-party articles can never override a newer official government notification."
)

llm.NURSING_SYSTEM_INSTRUCTIONS = augmented_instructions

q1 = "What is the latest B.Sc Nursing counselling schedule for Tamil Nadu 2026–27?"
print("="*80)
print("TESTING Q1:", q1)
ans1 = llm.generate_answer_detailed(q1, retriever, web_results=web_bsc, routing_mode="WEB_ONLY")
print("ANSWER 1:\n", ans1.get("answer"))

q2 = "What are the latest Staff Nurse recruitment notifications in Tamil Nadu? Mention vacancies, eligibility and application deadlines."
print("="*80)
print("TESTING Q2:", q2)
ans2 = llm.generate_answer_detailed(q2, retriever, web_results=web_rec, routing_mode="BOTH")
print("ANSWER 2:\n", ans2.get("answer"))

q3 = "What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?"
print("="*80)
print("TESTING Q3:", q3)
ans3 = llm.generate_answer_detailed(q3, retriever, web_results=web_msc, routing_mode="BOTH")
print("ANSWER 3:\n", ans3.get("answer"))

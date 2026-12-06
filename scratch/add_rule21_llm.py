import re

with open('llm.py', 'r', encoding='utf-8') as f:
    code = f.read()

target = '''    "20. GNM to M.Sc. Nursing Pathway: When asked whether a GNM graduate can apply for M.Sc. Nursing, clearly state that a candidate holding only a Diploma in General Nursing and Midwifery (GNM) CANNOT apply directly to M.Sc. Nursing. M.Sc. Nursing is a postgraduate Master's degree programme that strictly requires a recognized Bachelor's degree (Basic B.Sc. Nursing or Post Basic B.Sc. Nursing) with a minimum of 55% aggregate marks, active RN/RM registration with the State Nursing Council, and at least 1 year of work/clinical experience. A GNM diploma holder must FIRST complete Post Basic B.Sc. Nursing (a 2-year undergraduate degree upgrade programme) to obtain a bachelor's degree before becoming eligible for M.Sc. Nursing."
)'''

replacement = '''    "20. GNM to M.Sc. Nursing Pathway: When asked whether a GNM graduate can apply for M.Sc. Nursing, clearly state that a candidate holding only a Diploma in General Nursing and Midwifery (GNM) CANNOT apply directly to M.Sc. Nursing. M.Sc. Nursing is a postgraduate Master's degree programme that strictly requires a recognized Bachelor's degree (Basic B.Sc. Nursing or Post Basic B.Sc. Nursing) with a minimum of 55% aggregate marks, active RN/RM registration with the State Nursing Council, and at least 1 year of work/clinical experience. A GNM diploma holder must FIRST complete Post Basic B.Sc. Nursing (a 2-year undergraduate degree upgrade programme) to obtain a bachelor's degree before becoming eligible for M.Sc. Nursing.\\n"
    "21. Faculty Recruitment Qualifications: When answering questions about qualifications for collegiate nursing faculty positions (such as Assistant Professor / Lecturer, Associate Professor, or Professor / Principal), the mandatory educational qualification is a postgraduate Master's degree in Nursing (M.Sc Nursing), NOT merely a Bachelor's degree. For Assistant Professor / Lecturer, the requirement is M.Sc (Nursing) with a minimum of 3 years teaching experience (Ph.D. in Nursing is desirable). Never state that a Bachelor's degree (B.Sc Nursing) alone is sufficient for an Assistant Professor or collegiate teaching faculty post."
)'''

target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')
code_norm = code.replace('\r\n', '\n')

if target_norm in code_norm:
    code_norm = code_norm.replace(target_norm, replacement_norm, 1)
    with open('llm.py', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(code_norm)
    print("SUCCESS: llm.py updated with Rule 21")
else:
    print("ERROR: Target not found")


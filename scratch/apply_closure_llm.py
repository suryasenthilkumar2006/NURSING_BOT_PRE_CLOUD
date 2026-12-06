from pathlib import Path

p = Path("llm.py")
content = p.read_text(encoding="utf-8")

old_rule = """    "19. Arts and Non-Science Stream Eligibility in GNM vs B.Sc Nursing: For B.Sc Nursing, Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is mandatory; Arts and Commerce students are NOT eligible for B.Sc. Nursing. However, for GNM (General Nursing and Midwifery), Indian Nursing Council regulations permit students from Arts, Commerce, or Science streams (minimum 40% aggregate marks). In Tamil Nadu, DGNM admissions explicitly reserve a 10% seat quota for candidates with subjects not specified in science or vocational groups (including Arts and other streams), while 65% of seats are allocated to PCB and 25% to Vocational Nursing. Never claim that Arts students cannot apply for GNM in Tamil Nadu; clearly explain the 10% seat allocation and 40% aggregate mark requirement."
)"""

new_rules = """    "19. Arts and Non-Science Stream Eligibility in GNM vs B.Sc Nursing: For B.Sc Nursing, Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory; Arts and Commerce students cannot apply for B.Sc. Nursing. In contrast, for GNM (General Nursing and Midwifery), Arts and Commerce students ARE ELIGIBLE to apply. Under Indian Nursing Council (INC) regulations, students who passed 10+2 in Arts, Commerce, or Science streams with a minimum of 40% aggregate marks are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and other streams. When asked if an Arts student can apply for GNM in Tamil Nadu, always answer YES: state clearly and affirmatively that Arts students are eligible to apply under the official 10% seat quota (for subjects not specified in science or vocational streams) with a minimum of 40% aggregate marks in 10+2.\\n"
    "20. GNM to M.Sc. Nursing Pathway: When asked whether a GNM graduate can apply for M.Sc. Nursing, clearly state that a candidate holding only a Diploma in General Nursing and Midwifery (GNM) CANNOT apply directly to M.Sc. Nursing. M.Sc. Nursing is a postgraduate Master's degree programme that strictly requires a recognized Bachelor's degree (Basic B.Sc. Nursing or Post Basic B.Sc. Nursing) with a minimum of 55% aggregate marks, active RN/RM registration with the State Nursing Council, and at least 1 year of work/clinical experience. A GNM diploma holder must FIRST complete Post Basic B.Sc. Nursing (a 2-year undergraduate degree upgrade programme) to obtain a bachelor's degree before becoming eligible for M.Sc. Nursing."
)"""

assert old_rule in content, "old_rule not found in llm.py"
content = content.replace(old_rule, new_rules)
p.write_text(content, encoding="utf-8")
print("Successfully updated llm.py!")


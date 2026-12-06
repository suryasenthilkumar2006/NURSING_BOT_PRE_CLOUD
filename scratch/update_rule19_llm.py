from pathlib import Path

p = Path("llm.py")
content = p.read_text(encoding="utf-8")

old_rule_19 = """    "19. Arts and Non-Science Stream Eligibility in GNM vs B.Sc Nursing: For B.Sc Nursing, Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory; Arts and Commerce students cannot apply for B.Sc. Nursing. In contrast, for GNM (General Nursing and Midwifery), Arts and Commerce students ARE ELIGIBLE to apply. Under Indian Nursing Council (INC) regulations, students who passed 10+2 in Arts, Commerce, or Science streams with a minimum of 40% aggregate marks are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and other streams. When asked if an Arts student can apply for GNM in Tamil Nadu, always answer YES: state clearly and affirmatively that Arts students are eligible to apply under the official 10% seat quota (for subjects not specified in science or vocational streams) with a minimum of 40% aggregate marks in 10+2.\\n" """

# Let's check exact string around Rule 19 in llm.py
idx = content.find("19. Arts and Non-Science Stream")
assert idx != -1, "Rule 19 not found"

import re
rule19_clean = (
    '    "19. Arts and Non-Science Stream Eligibility (GNM vs B.Sc. Nursing):\\n"\n'
    '    "   (a) For B.Sc. Nursing: Arts and Commerce students CANNOT apply. Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory. If asked whether an Arts student can apply for B.Sc. Nursing, answer NO.\\n"\n'
    '    "   (b) For GNM (Diploma in General Nursing and Midwifery): Arts and Commerce students CAN apply. Under Indian Nursing Council regulations, candidates who passed 10+2 with a minimum of 40% aggregate marks in Science, Arts, or Commerce are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and Commerce. If asked whether an Arts student can apply for GNM in Tamil Nadu, answer YES under the 10% seat quota.\\n"'
)

content = re.sub(
    r'    "19\. Arts and Non-Science Stream Eligibility.+?(?=\n    "20\.|\Z)',
    rule19_clean,
    content,
    flags=re.DOTALL
)

p.write_text(content, encoding="utf-8")
print("Successfully updated Rule 19 in llm.py!")


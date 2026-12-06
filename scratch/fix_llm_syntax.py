from pathlib import Path

p = Path("llm.py")
content = p.read_text(encoding="utf-8")

broken_rule = """    "19. Arts and Non-Science Stream Eligibility (GNM vs B.Sc. Nursing):
"
    "   (a) For B.Sc. Nursing: Arts and Commerce students CANNOT apply. Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory. If asked whether an Arts student can apply for B.Sc. Nursing, answer NO.
"
    "   (b) For GNM (Diploma in General Nursing and Midwifery): Arts and Commerce students CAN apply. Under Indian Nursing Council regulations, candidates who passed 10+2 with a minimum of 40% aggregate marks in Science, Arts, or Commerce are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and Commerce. If asked whether an Arts student can apply for GNM in Tamil Nadu, answer YES under the 10% seat quota.
" """

fixed_rule = """    "19. Arts and Non-Science Stream Eligibility (GNM vs B.Sc. Nursing): (a) For B.Sc. Nursing: Arts and Commerce students CANNOT apply. Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory. If asked whether an Arts student can apply for B.Sc. Nursing, answer NO. (b) For GNM (Diploma in General Nursing and Midwifery): Arts and Commerce students CAN apply. Under Indian Nursing Council regulations, candidates who passed 10+2 with a minimum of 40% aggregate marks in Science, Arts, or Commerce are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and Commerce. If asked whether an Arts student can apply for GNM in Tamil Nadu, answer YES under the 10% seat quota.\\n" """

assert broken_rule in content, "broken_rule not found"
content = content.replace(broken_rule, fixed_rule)
p.write_text(content, encoding="utf-8")
print("Successfully fixed llm.py syntax!")


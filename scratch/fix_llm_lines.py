from pathlib import Path

p = Path("llm.py")
lines = p.read_text(encoding="utf-8").splitlines()

clean_line_19 = '    "19. Arts and Non-Science Stream Eligibility (GNM vs B.Sc. Nursing): (a) For B.Sc. Nursing: Arts and Commerce students CANNOT apply. Higher Secondary (10+2) with Physics, Chemistry, Biology (PCB) and English is strictly mandatory. If asked whether an Arts student can apply for B.Sc. Nursing, answer NO. (b) For GNM (Diploma in General Nursing and Midwifery): Arts and Commerce students CAN apply. Under Indian Nursing Council regulations, candidates who passed 10+2 with a minimum of 40% aggregate marks in Science, Arts, or Commerce are eligible. In Tamil Nadu, DGNM admission regulations explicitly allocate a 10% seat quota for candidates with subjects not specified in science (65%) or vocational nursing (25%) groups, which includes Arts and Commerce. If asked whether an Arts student can apply for GNM in Tamil Nadu, answer YES under the 10% seat quota.\\n"'

# lines 104 through 109 inclusive are replaced with clean_line_19
new_lines = lines[:104] + [clean_line_19] + lines[110:]
p.write_text("\n".join(new_lines), encoding="utf-8")
print("Successfully replaced lines in llm.py!")


from pathlib import Path
p = Path("llm.py")
lines = p.read_text(encoding="utf-8").splitlines()
for i in range(102, 114):
    print(f"{i+1}: {repr(lines[i])}")


import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from query_rewriter import rewrite_query

hist = [
    {"role": "user", "content": "Tell me about B.Sc Nursing in Tamil Nadu."},
    {"role": "assistant", "content": "B.Sc Nursing is a 4-year undergraduate degree in Tamil Nadu."}
]

q, w, t = rewrite_query("When does counselling start for that?", hist)
print(f"Result: '{q}' | was_rewritten: {w}")
print("Telemetry:", t)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from query_rewriter import is_rewrite_needed, rewrite_query

print("=== 1. TESTING is_rewrite_needed() HEURISTIC ===")

history_bsc = [
    {"role": "user", "content": "What is B.Sc Nursing?"},
    {"role": "assistant", "content": "B.Sc Nursing is a 4-year undergraduate degree program."}
]

# Standalone queries should return False
assert is_rewrite_needed("What is B.Sc Nursing?", history_bsc) is False
assert is_rewrite_needed("What is GNM?", history_bsc) is False
assert is_rewrite_needed("What is the eligibility for B.Sc Nursing in India?", history_bsc) is False
assert is_rewrite_needed("What are the nursing career opportunities in India?", history_bsc) is False
assert is_rewrite_needed("Hello", history_bsc) is False
assert is_rewrite_needed("Who are you?", history_bsc) is False
assert is_rewrite_needed("Thank you", history_bsc) is False
print(" All standalone queries correctly returned False!")

# Dependent queries should return True
assert is_rewrite_needed("How many years does it take?", history_bsc) is True
assert is_rewrite_needed("What subjects are taught in the course?", history_bsc) is True
assert is_rewrite_needed("What are the career opportunities after completing it?", history_bsc) is True
assert is_rewrite_needed("What about its eligibility?", history_bsc) is True
assert is_rewrite_needed("What is its duration?", history_bsc) is True
print(" All dependent queries correctly returned True!")

# Empty history should return False
assert is_rewrite_needed("How many years does it take?", []) is False
assert is_rewrite_needed("How many years does it take?", None) is False
print(" Empty history correctly returned False!")

print("\n=== 2. TESTING rewrite_query() WITH STANDALONE QUERY ===")
q_standalone = "What is the eligibility for B.Sc Nursing in India?"
res_q, was_rw, telem = rewrite_query(q_standalone, history_bsc)
assert res_q == q_standalone
assert was_rw is False
print(f" Standalone query bypass passed: was_rewritten={was_rw}")

print("\n=== 3. TESTING rewrite_query() WITH DEPENDENT QUERY ===")
q_dep = "How many years does it take?"
res_rw, was_rw2, telem2 = rewrite_query(q_dep, history_bsc)
print(f" Dependent query: '{q_dep}' -> '{res_rw}' (was_rewritten={was_rw2}, latency={telem2['latency_ms']}ms)")
assert was_rw2 is True
assert "b.sc" in res_rw.lower() or "nurs" in res_rw.lower()

print("\n=== 4. TESTING FAILURE FALLBACK ===")
# Test invalid model or timeout fallback
res_fail, was_rw_fail, telem_fail = rewrite_query("How many years does it take?", history_bsc, timeout=0)
assert res_fail == "How many years does it take?"
assert was_rw_fail is False
print(f" Failure fallback passed cleanly: was_rewritten={was_rw_fail}")

print("\nALL QUERY REWRITER UNIT TESTS PASSED SUCCESSFULLY!")


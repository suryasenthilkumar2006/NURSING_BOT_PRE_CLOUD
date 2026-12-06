from pathlib import Path

p = Path("retriever.py")
content = p.read_text(encoding="utf-8")

old_text = """        # Arts / Commerce / Non-science stream queries (Phase 12.3.2 Stabilization)
        if any(w in q_lower for w in ["art", "arts", "commerce", "humanities", "stream", "vocational", "other subject"]):
            expansions.append("10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects vocational arts")"""

new_text = """        # Arts / Commerce / Non-science stream queries (Phase 12.3.2 Stabilization)
        if any(w in q_lower for w in ["art", "arts", "commerce", "humanities", "stream", "vocational", "other subject"]):
            expansions.append("10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects vocational arts")

        # GNM to M.Sc pathway queries (Phase 12.3.2 Closure)
        if any(w in q_lower for w in ["gnm", "general nursing"]) and any(w in q_lower for w in ["m.sc", "msc", "master"]):
            expansions.append("Post Basic B.Sc Nursing degree prerequisite eligibility upgrade M.Sc Nursing")"""

assert old_text in content, "old_text not found in retriever.py"
content = content.replace(old_text, new_text)
p.write_text(content, encoding="utf-8")
print("Successfully updated retriever.py!")


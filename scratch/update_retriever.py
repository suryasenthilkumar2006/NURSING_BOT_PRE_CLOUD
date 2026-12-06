from pathlib import Path

retriever_path = Path("retriever.py")
content = retriever_path.read_text(encoding="utf-8")

target_expansion = """        # Admission eligibility queries (Phase 12.3.2)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

        if any(w in q_lower for w in ["fee", "fees", "cost", "tuition"]):"""

new_expansion = """        # Admission eligibility queries (Phase 12.3.2)
        if any(w in q_lower for w in [
            "eligibility", "eligible", "admission criteria", "qualifying examination",
            "qualifying exam", "requirements to join", "requirements to study",
            "apply for", "can an", "can a"
        ]):
            expansions.append("admission eligibility criteria higher secondary 10+2 qualifying subjects minimum marks age")

        # Arts / Commerce / Non-science stream queries (Phase 12.3.2 Stabilization)
        if any(w in q_lower for w in ["art", "arts", "commerce", "humanities", "stream", "vocational", "other subject"]):
            expansions.append("10% of seats 10% seat subject group Subject not specified in items i and ii qualifying examination subjects vocational arts")

        if any(w in q_lower for w in ["fee", "fees", "cost", "tuition"]):"""

assert target_expansion in content, "target_expansion not found in retriever.py"
content = content.replace(target_expansion, new_expansion)

retriever_path.write_text(content, encoding="utf-8")
print("Successfully updated retriever.py!")

import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm import _call_ollama

prompt_template = """You are a search query reformulator for a nursing career and education assistant.
Given the chat history and a follow-up question, rewrite the follow-up question into a single, standalone search query.

Rules:
1. Replace pronouns ("it", "this", "its", "the course", "the program") with the exact qualification or topic from chat history.
2. If no foreign country is mentioned, default to India / Tamil Nadu. If an overseas country (like UK, Canada, Australia) is mentioned, preserve that country.
3. Keep the specific intent of the follow-up question (e.g. duration, syllabus, eligibility, career, higher education, registration).
4. Output ONLY the standalone search query. Do NOT answer the question. No quotes, explanations, or prefixes.

Examples:
Chat History:
Student: What is B.Sc Nursing?
Assistant: B.Sc Nursing is a 4-year undergraduate degree program.
Follow-up: How many years does it take?
Rewritten Query: What is the duration of the B.Sc Nursing programme in India?

Chat History:
Student: What is GNM?
Assistant: General Nursing and Midwifery is a 3-year diploma.
Follow-up: What can I study after completing it?
Rewritten Query: What higher education programmes can I study after completing GNM in India?

Chat History:
Student: How can an Indian nurse work in the UK?
Assistant: You need registration with the UK Nursing and Midwifery Council (NMC).
Follow-up: What is the exam?
Rewritten Query: What exam is required for nursing registration with the UK NMC?

Chat History:
{history}
Follow-up: {question}
Rewritten Query:"""

test_cases = [
    {
        "history": "Student: What is B.Sc Nursing?\nAssistant: B.Sc Nursing is a 4-year bachelor's degree program in India.",
        "question": "How many years does it take?"
    },
    {
        "history": "Student: What is GNM?\nAssistant: General Nursing and Midwifery is a 3-year diploma course.",
        "question": "What can I study after completing it?"
    },
    {
        "history": "Student: How can an Indian nurse work in the UK?\nAssistant: You must obtain registration with the UK NMC.",
        "question": "What is NMC registration?"
    },
    {
        "history": "Student: What are the nursing specializations?\nAssistant: Specializations include Critical Care, Oncology, Pediatric, and Cardiology.",
        "question": "Which one is related to children?"
    }
]

print("=== TESTING REFINED PROMPT ===")
for idx, tc in enumerate(test_cases, 1):
    p = prompt_template.format(history=tc["history"], question=tc["question"])
    t0 = time.time()
    ans, telem = _call_ollama(prompt=p, temperature=0.0, num_predict=60, timeout=20)
    clean_ans = ans.split("\n")[0].strip().strip('"').strip("'")
    if clean_ans.lower().startswith("rewritten query:"):
        clean_ans = clean_ans[len("rewritten query:"):].strip()
    dur = round(time.time() - t0, 2)
    print(f"Case {idx}: {tc['question']} -> ({dur}s) {clean_ans}")


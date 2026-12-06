import sys
from pathlib import Path
import time
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm import _call_ollama, OLLAMA_URL, OLLAMA_MODEL

prompt_template = """You are an expert search query reformulator for a nursing education and career database.
Given the recent chat history and a follow-up question, rewrite the follow-up question into a single, standalone search query.

Rules:
1. Resolve pronouns (such as "it", "its", "this", "the course", "the program") to the specific nursing qualification or topic discussed in the chat history.
2. Preserve the specific jurisdiction (e.g., UK, Tamil Nadu, India) and regulatory body (e.g., UK NMC, TNNMC, INC).
3. Output ONLY the rewritten query text. Do NOT answer the question. Do NOT include quotes, explanations, or labels like "Rewritten Query:".

Examples:
Chat History:
Student: What is B.Sc Nursing?
Assistant: B.Sc Nursing is a 4-year undergraduate degree program.
Follow-up: How many years does it take?
Rewritten Query: What is the duration of the B.Sc Nursing programme in India?

Chat History:
Student: How can an Indian nurse work in the UK?
Assistant: You must obtain registration with the UK Nursing and Midwifery Council (NMC).
Follow-up: What is the exam?
Rewritten Query: What examination is required for overseas nurses to register with the UK NMC?

Chat History:
{history}
Follow-up: {question}
Rewritten Query:"""

test_cases = [
    {
        "history": "Student: What is B.Sc Nursing?\nAssistant: B.Sc Nursing is a 4-year bachelor's degree program.",
        "question": "How many years does it take?"
    },
    {
        "history": "Student: How can an Indian nurse work in the UK?\nAssistant: Registration with the UK NMC (Nursing and Midwifery Council) is required.",
        "question": "What is NMC registration?"
    },
    {
        "history": "Student: How can an Indian nurse work in the UK?\nAssistant: Registration with the UK NMC is required.\nStudent: What is NMC registration?\nAssistant: It is registration with the UK Nursing and Midwifery Council.",
        "question": "What is the exam?"
    },
    {
        "history": "Student: What is GNM?\nAssistant: General Nursing and Midwifery is a 3-year diploma course.",
        "question": "What can I study after completing it?"
    },
    {
        "history": "Student: What are the nursing specializations?\nAssistant: Specializations include Critical Care, Oncology, Pediatric, and Cardiology.",
        "question": "Which one is related to children?"
    }
]

print("=== TESTING QUERY REWRITING PROMPT WITH QWEN2.5:1.5B ===")
for idx, tc in enumerate(test_cases, 1):
    p = prompt_template.format(history=tc["history"], question=tc["question"])
    t0 = time.time()
    ans, telem = _call_ollama(prompt=p, temperature=0.0, num_predict=60, timeout=30)
    # Clean output
    clean_ans = ans.split("\n")[0].strip().strip('"').strip("'")
    if clean_ans.lower().startswith("rewritten query:"):
        clean_ans = clean_ans[len("rewritten query:"):].strip()
    dur = round(time.time() - t0, 2)
    print(f"\nCase {idx}:")
    print(f" History: {tc['history'].splitlines()[-1]}")
    print(f" Question: {tc['question']}")
    print(f" Rewritten ({dur}s): {clean_ans}")


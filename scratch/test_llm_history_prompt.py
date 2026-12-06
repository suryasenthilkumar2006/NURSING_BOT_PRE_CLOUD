import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retriever import KnowledgeBaseRetriever
import llm

retriever = KnowledgeBaseRetriever()

# Test 1: Without history
print("--- TEST WITHOUT HISTORY ---")
q1 = "How many years does it take?"
res1 = llm.generate_answer_detailed(q1, retriever)
print(f"Q: {q1}")
print(f"Answer without history:\n{res1['answer']}\n")

# Test 2: With history about B.Sc Nursing
print("--- TEST WITH HISTORY (B.Sc Nursing) ---")
history_bsc = [
    {"role": "user", "content": "What is B.Sc Nursing?"},
    {"role": "assistant", "content": "B.Sc Nursing is a 4-year undergraduate degree program recognized by the Indian Nursing Council."}
]

# Let's test how prompt formatting affects Ollama
prompt_with_history = f"""{llm.NURSING_SYSTEM_INSTRUCTIONS}

PREVIOUS CONVERSATION:
Student: What is B.Sc Nursing?
Assistant: B.Sc Nursing is a 4-year undergraduate degree program recognized by the Indian Nursing Council.

CONTEXT:
[Source 1: BSc_Nursing_Tamil_Nadu_2026-27_RAG_Knowledge_Base.json]
The B.Sc. Nursing degree course shall be of 4 years duration comprising 8 semesters.

QUESTION:
How many years does it take?

ANSWER:
"""

ans, telem = llm._call_ollama(prompt_with_history)
print(f"Answer WITH history:\n{ans}\n")


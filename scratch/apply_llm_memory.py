from pathlib import Path
import re

path = Path("llm.py")
content = path.read_text(encoding="utf-8")

# 1. Update _call_openai signature and input
old_call_openai = '''def _call_openai(
    question: str,
    context: str,
    instructions: str = NURSING_SYSTEM_INSTRUCTIONS,
    model: str = OPENAI_MODEL,
    client = None
) -> Tuple[str, Dict[str, Any]]:
    """
    Execute generation using the official OpenAI Responses API.
    Extracts response.output_text and records token usage and latency.
    """
    import openai

    if client is None:
        client = get_openai_client()

    user_input = f"CONTEXT:\\n{context}\\n\\nQUESTION:\\n{question}\\n\\nANSWER:"'''

new_call_openai = '''def _call_openai(
    question: str,
    context: str,
    instructions: str = NURSING_SYSTEM_INSTRUCTIONS,
    model: str = OPENAI_MODEL,
    client = None,
    history_str: str = ""
) -> Tuple[str, Dict[str, Any]]:
    """
    Execute generation using the official OpenAI Responses API.
    Extracts response.output_text and records token usage and latency.
    """
    import openai

    if client is None:
        client = get_openai_client()

    user_input = ""
    if history_str:
        user_input += f"{history_str}\\n"
    user_input += f"CONTEXT:\\n{context}\\n\\nQUESTION:\\n{question}\\n\\nANSWER:"'''

# Normalize line endings for replacement
content_norm = content.replace("\r\n", "\n")
old_call_openai_norm = old_call_openai.replace("\r\n", "\n")
new_call_openai_norm = new_call_openai.replace("\r\n", "\n")

if old_call_openai_norm in content_norm:
    content_norm = content_norm.replace(old_call_openai_norm, new_call_openai_norm, 1)
    print("Updated _call_openai.")
else:
    print("WARNING: Could not find old _call_openai!")

# 2. Update generate_answer_detailed signature
old_sig = "def generate_answer_detailed(question: str, retriever: Optional[KnowledgeBaseRetriever] = None) -> Dict[str, Any]:"
new_sig = "def generate_answer_detailed(question: str, retriever: Optional[KnowledgeBaseRetriever] = None, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:"

if old_sig in content_norm:
    content_norm = content_norm.replace(old_sig, new_sig, 1)
    print("Updated generate_answer_detailed signature.")
else:
    print("WARNING: Could not find generate_answer_detailed signature!")

# 3. Add history formatting before Step 6 prompt building
old_prompt_block = '''    # Step 6: Build the full prompt for Ollama
    prompt = f"""{NURSING_SYSTEM_INSTRUCTIONS}

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""'''

new_prompt_block = '''    # Format conversation history if provided
    history_str = ""
    if history:
        history_lines = []
        for msg in history:
            role = "Student" if msg.get("role") == "user" else "Assistant"
            content_msg = (msg.get("content") or "").strip()
            if content_msg:
                history_lines.append(f"{role}: {content_msg}")
        if history_lines:
            history_str = "PREVIOUS CONVERSATION CONTEXT:\\n" + "\\n".join(history_lines) + "\\n\\n"

    # Step 6: Build the full prompt for Ollama
    prompt = f"""{NURSING_SYSTEM_INSTRUCTIONS}

{history_str}CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""'''

old_prompt_norm = old_prompt_block.replace("\r\n", "\n")
new_prompt_norm = new_prompt_block.replace("\r\n", "\n")

if old_prompt_norm in content_norm:
    content_norm = content_norm.replace(old_prompt_norm, new_prompt_norm, 1)
    print("Updated prompt block with history_str.")
else:
    print("WARNING: Could not find old prompt block!")

# 4. Pass history_str to _call_openai
old_openai_call = '''            answer, telemetry = _call_openai(
                question=question,
                context=context,
                instructions=NURSING_SYSTEM_INSTRUCTIONS,
                model=active_model
            )'''

new_openai_call = '''            answer, telemetry = _call_openai(
                question=question,
                context=context,
                instructions=NURSING_SYSTEM_INSTRUCTIONS,
                model=active_model,
                history_str=history_str
            )'''

old_openai_norm = old_openai_call.replace("\r\n", "\n")
new_openai_norm = new_openai_call.replace("\r\n", "\n")

if old_openai_norm in content_norm:
    content_norm = content_norm.replace(old_openai_norm, new_openai_norm, 1)
    print("Updated _call_openai invocation with history_str.")
else:
    print("WARNING: Could not find old _call_openai invocation!")

# 5. Update generate_answer signature
old_gen_ans = "def generate_answer(question: str, retriever: KnowledgeBaseRetriever) -> str:"
new_gen_ans = "def generate_answer(question: str, retriever: KnowledgeBaseRetriever, history: Optional[List[Dict[str, str]]] = None) -> str:"

if old_gen_ans in content_norm:
    content_norm = content_norm.replace(old_gen_ans, new_gen_ans, 1)
    print("Updated generate_answer signature.")
else:
    print("WARNING: Could not find generate_answer signature!")

old_gen_call = 'res = generate_answer_detailed(question, retriever)'
new_gen_call = 'res = generate_answer_detailed(question, retriever, history=history)'

if old_gen_call in content_norm:
    content_norm = content_norm.replace(old_gen_call, new_gen_call, 1)
    print("Updated generate_answer body.")
else:
    print("WARNING: Could not find generate_answer body!")

path.write_text(content_norm, encoding="utf-8")
print("llm.py successfully updated and saved.")


"""
Nursing Career Assistant - LLM Generation Layer.

Supports dual LLM backends:
1. Ollama (Default local offline provider: qwen2.5:1.5b)
2. OpenAI (Cloud provider: official SDK via Responses API)

Features:
- Preserves full backward-compatible signature: generate_answer(question, retriever) -> str
- Provides structured metadata extraction: generate_answer_detailed(question, retriever) -> dict
- Preserves pre-RAG greeting and conversational shortcuts
- Injects verified top-3 reranked passages and StructuredQueryEngine records
- Configurable via .env: LLM_PROVIDER, OPENAI_MODEL, OPENAI_API_KEY, LLM_FALLBACK_ENABLED
- Detailed error handling separating billing/credits, rate limits, authentication, and invalid models
- Zero silent fallbacks: strict error isolation unless LLM_FALLBACK_ENABLED=true
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import requests
from dotenv import load_dotenv

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))

load_dotenv(dotenv_path=PROJECT_DIR / ".env")
load_dotenv()

from retriever import KnowledgeBaseRetriever

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("NursingLLM")

# Configuration from Environment
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
MODEL_NAME = OLLAMA_MODEL  # Backward compatibility alias

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

_fallback_raw = os.getenv("LLM_FALLBACK_ENABLED", "false").strip().lower()
LLM_FALLBACK_ENABLED = _fallback_raw in ("true", "1", "yes")

# Lazy-loaded OpenAI client
_openai_client = None


def get_openai_client():
    """Lazily initialize the official OpenAI client."""
    global _openai_client
    if _openai_client is None:
        try:
            import openai
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            if not api_key:
                raise ValueError("OPENAI_API_KEY is not set in environment or .env file.")
            _openai_client = OpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("The 'openai' package is not installed. Run: pip install openai")
    return _openai_client


# System prompt and domain rules
NURSING_SYSTEM_INSTRUCTIONS = (
    "You are a nursing career information assistant.\n\n"
    "Answer the user's question using the supplied context.\n\n"
    "Instructions:\n"
    "1. Identify the passages most relevant to the question.\n"
    "2. For qualification-specific questions, prioritize records matching the requested qualification.\n"
    "3. Use only facts supported by the relevant passages.\n"
    "4. Do not invent career roles, eligibility rules, salaries, admission requirements, or programme durations.\n"
    "5. Do not confuse career roles with higher-study programmes.\n"
    "6. If the context does not establish the answer, explain that the available information is insufficient.\n"
    "7. Give a clear, concise answer.\n"
    "8. Cite supporting passages using labels such as [Source 1].\n"
    "9. Only cite sources that support the statements made.\n"
    "10. Do not treat unverified claims as established facts.\n"
    "11. Never invent semester counts, durations, or subjects: if the supplied context does not state the semester count or syllabus for the requested course, explicitly state that this information is not detailed in the available records.\n"
    "12. Never mix qualifications: do not use M.Sc or postgraduate syllabus records to answer questions about B.Sc or undergraduate courses, and vice versa."
)


def _call_ollama(
    prompt: str,
    url: str = OLLAMA_URL,
    model: str = OLLAMA_MODEL,
    temperature: float = 0.0,
    num_predict: int = 400,
    timeout: int = 180
) -> Tuple[str, Dict[str, Any]]:
    """Execute generation using local Ollama instance."""
    t0 = time.time()
    response = requests.post(
        url,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": num_predict,
            },
        },
        timeout=timeout,
    )
    duration_ms = round((time.time() - t0) * 1000, 2)
    response.raise_for_status()

    data = response.json()
    answer = data.get("response", "").strip()
    if not answer:
        raise RuntimeError(f"Ollama returned an empty response: {data}")

    telemetry = {
        "provider": "ollama",
        "model": model,
        "latency_ms": duration_ms,
        "eval_count": data.get("eval_count"),
        "prompt_eval_count": data.get("prompt_eval_count")
    }
    return answer, telemetry


def _call_openai(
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

    user_input = f"CONTEXT:\n{context}\n\nQUESTION:\n{question}\n\nANSWER:"

    t0 = time.time()
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=user_input,
    )
    duration_ms = round((time.time() - t0) * 1000, 2)

    # Extract text from Responses API output
    answer = getattr(response, "output_text", None)
    if answer is None:
        # Fallback inspection for alternative response structures
        if hasattr(response, "choices") and response.choices:
            answer = response.choices[0].message.content
        else:
            answer = str(response)

    answer = str(answer).strip()

    # Extract token telemetry where available
    usage = getattr(response, "usage", None)
    input_tokens = getattr(usage, "input_tokens", None) if usage else None
    output_tokens = getattr(usage, "output_tokens", None) if usage else None
    total_tokens = getattr(usage, "total_tokens", None) if usage else None

    telemetry = {
        "provider": "openai",
        "model": getattr(response, "model", model),
        "latency_ms": duration_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens
    }
    return answer, telemetry


def generate_answer_detailed(question: str, retriever: KnowledgeBaseRetriever) -> Dict[str, Any]:
    """
    Core answer generation function returning structured metadata.

    Returns:
    {
        "success": bool,
        "question": str,
        "answer": str,
        "sources": List[str],
        "provider": str,
        "model": str,
        "telemetry": Dict[str, Any],
        "error": Optional[str]
    }
    """
    provider = os.getenv("LLM_PROVIDER", LLM_PROVIDER).strip().lower()
    active_model = os.getenv("OPENAI_MODEL", OPENAI_MODEL) if provider == "openai" else os.getenv("OLLAMA_MODEL", OLLAMA_MODEL)
    fallback_enabled = os.getenv("LLM_FALLBACK_ENABLED", str(LLM_FALLBACK_ENABLED)).strip().lower() in ("true", "1", "yes")

    if not isinstance(question, str) or not question.strip():
        return {
            "success": False,
            "question": question,
            "answer": "Please ask a valid nursing question.",
            "sources": [],
            "provider": provider,
            "model": active_model,
            "telemetry": {},
            "error": "Empty or invalid question"
        }

    # Step 1: Normalize user input
    normalized_question = question.lower().strip().rstrip("!.,? ")

    # Step 2: Handle greetings without RAG
    greetings = {
        "hi", "hii", "hiii", "hello", "hey", "heyy",
        "good morning", "good afternoon", "good evening", "vanakkam"
    }
    if normalized_question in greetings:
        answer = (
            "Hello! Welcome to the Nursing Career Assistant. "
            "I can help you explore nursing courses, eligibility, "
            "career opportunities, colleges, admissions, and "
            "higher studies. How can I help you today?"
        )
        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": [],
            "provider": provider,
            "model": active_model,
            "telemetry": {"latency_ms": 0.0},
            "error": None
        }

    # Step 3: Handle common conversational messages without RAG
    casual_responses = {
        "how are you": (
            "I'm doing well, thank you! I'm ready to help you explore nursing courses and career opportunities. "
            "How can I help you today?"
        ),
        "how are you doing": "I'm ready to help! What would you like to know about nursing?",
        "what's up": "I'm here and ready to help with nursing-related questions. What would you like to explore?",
        "thank you": "You're welcome! Feel free to ask me another nursing-related question.",
        "thanks": "You're welcome! How else can I help you?",
        "bye": "Goodbye! Feel free to return whenever you have questions about nursing education or careers.",
        "goodbye": "Goodbye! Best wishes for your learning journey.",
        "who are you": (
            "I'm a Nursing Career Assistant designed to help you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "what can you do": (
            "I can help you explore nursing courses, admission eligibility, career pathways, higher studies, "
            "and nursing-related opportunities using the available knowledge base."
        ),
    }
    if normalized_question in casual_responses:
        answer = casual_responses[normalized_question]
        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": [],
            "provider": provider,
            "model": active_model,
            "telemetry": {"latency_ms": 0.0},
            "error": None
        }

    # Step 4: Retrieve and rerank nursing passages
    print("\nSearching nursing knowledge base...")
    results = retriever.search(question)

    if not results:
        answer = "The available information does not establish the answer."
        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": [],
            "provider": provider,
            "model": active_model,
            "telemetry": {},
            "error": None
        }

    # Step 5: Build context from retrieved passages
    context_parts = []
    sources = []
    for index, result in enumerate(results, start=1):
        metadata = result.get("metadata") or {}
        source_file = metadata.get("source_file", "Unknown source")
        context_parts.append(f"[Source {index}: {source_file}]\n{result['text']}")
        sources.append(source_file)

    context = "\n\n".join(context_parts)
    unique_sources = list(dict.fromkeys(sources))
    print(f"Retrieved {len(results)} passages.")

    # Diagnostic output
    print("\n========== CONTEXT SENT TO LLM ==========")
    print(context)
    print("=========================================\n")

    # Step 6: Build the full prompt for Ollama
    prompt = f"""{NURSING_SYSTEM_INSTRUCTIONS}

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    # Step 7: Route to the configured provider
    answer = None
    telemetry = {}
    error_msg = None

    if provider == "openai":
        import openai
        print(f"Generating answer with OpenAI ({active_model}) Responses API...")

        try:
            answer, telemetry = _call_openai(
                question=question,
                context=context,
                instructions=NURSING_SYSTEM_INSTRUCTIONS,
                model=active_model
            )
            print(f"OpenAI generation complete. (Latency: {telemetry.get('latency_ms')}ms, "
                  f"InTokens: {telemetry.get('input_tokens')}, OutTokens: {telemetry.get('output_tokens')})")

        except openai.RateLimitError as err:
            err_text = str(err)
            is_quota = "credit" in err_text.lower() or "quota" in err_text.lower()
            err_kind = "Insufficient Credits / Quota Exceeded (HTTP 429)" if is_quota else "Rate Limit Exceeded (HTTP 429)"
            controlled_msg = (
                f"[OpenAI Error: {err_kind}. Please check organization credits at "
                f"https://platform.openai.com/settings/organization/billing/]"
            )
            logger.error(f"OpenAI generation failed: {err_kind} - {err}")

            if fallback_enabled:
                print(f"\n[FALLBACK TRIGGERED] {err_kind}. LLM_FALLBACK_ENABLED=true. Routing to local Ollama ({OLLAMA_MODEL})...")
                answer, telemetry = _call_ollama(prompt=prompt)
            else:
                print(f"\n[ERROR] {controlled_msg}")
                print("LLM_FALLBACK_ENABLED is false; fallback to Ollama was suppressed.")
                return {
                    "success": False,
                    "question": question,
                    "answer": controlled_msg,
                    "sources": unique_sources,
                    "provider": provider,
                    "model": active_model,
                    "telemetry": {},
                    "error": controlled_msg
                }

        except openai.AuthenticationError as err:
            controlled_msg = "[OpenAI Error: Authentication failed (HTTP 401). Please check OPENAI_API_KEY in .env.]"
            logger.error(f"OpenAI authentication failed: {err}")
            if fallback_enabled:
                print(f"\n[FALLBACK TRIGGERED] Authentication failed. Routing to local Ollama ({OLLAMA_MODEL})...")
                answer, telemetry = _call_ollama(prompt=prompt)
            else:
                print(f"\n[ERROR] {controlled_msg}")
                return {
                    "success": False,
                    "question": question,
                    "answer": controlled_msg,
                    "sources": unique_sources,
                    "provider": provider,
                    "model": active_model,
                    "telemetry": {},
                    "error": controlled_msg
                }

        except openai.NotFoundError as err:
            controlled_msg = f"[OpenAI Error: Model '{active_model}' not found or inaccessible (HTTP 404).]"
            logger.error(f"OpenAI model not found: {err}")
            if fallback_enabled:
                print(f"\n[FALLBACK TRIGGERED] Model '{active_model}' not found. Routing to local Ollama ({OLLAMA_MODEL})...")
                answer, telemetry = _call_ollama(prompt=prompt)
            else:
                print(f"\n[ERROR] {controlled_msg}")
                return {
                    "success": False,
                    "question": question,
                    "answer": controlled_msg,
                    "sources": unique_sources,
                    "provider": provider,
                    "model": active_model,
                    "telemetry": {},
                    "error": controlled_msg
                }

        except openai.APIConnectionError as err:
            controlled_msg = f"[OpenAI Error: Network/connection error while reaching api.openai.com: {err}]"
            logger.error(f"OpenAI network error: {err}")
            if fallback_enabled:
                print(f"\n[FALLBACK TRIGGERED] Network connection failed. Routing to local Ollama ({OLLAMA_MODEL})...")
                answer, telemetry = _call_ollama(prompt=prompt)
            else:
                print(f"\n[ERROR] {controlled_msg}")
                return {
                    "success": False,
                    "question": question,
                    "answer": controlled_msg,
                    "sources": unique_sources,
                    "provider": provider,
                    "model": active_model,
                    "telemetry": {},
                    "error": controlled_msg
                }

        except Exception as err:
            controlled_msg = f"[OpenAI Error: Unexpected error: {err}]"
            logger.error(f"OpenAI unexpected failure: {err}")
            if fallback_enabled:
                print(f"\n[FALLBACK TRIGGERED] Unexpected OpenAI error. Routing to local Ollama ({OLLAMA_MODEL})...")
                answer, telemetry = _call_ollama(prompt=prompt)
            else:
                print(f"\n[ERROR] {controlled_msg}")
                return {
                    "success": False,
                    "question": question,
                    "answer": controlled_msg,
                    "sources": unique_sources,
                    "provider": provider,
                    "model": active_model,
                    "telemetry": {},
                    "error": controlled_msg
                }

    else:
        # Default Ollama provider
        print(f"Generating answer with local Ollama model ({OLLAMA_MODEL})...")
        try:
            answer, telemetry = _call_ollama(prompt=prompt)
            print(f"Ollama generation complete. (Latency: {telemetry.get('latency_ms')}ms)")
        except requests.RequestException as err:
            controlled_msg = f"[Ollama Error: Could not reach Ollama at {OLLAMA_URL}. Ensure Ollama is running: {err}]"
            logger.error(controlled_msg)
            return {
                "success": False,
                "question": question,
                "answer": controlled_msg,
                "sources": unique_sources,
                "provider": "ollama",
                "model": OLLAMA_MODEL,
                "telemetry": {},
                "error": controlled_msg
            }

    return {
        "success": True,
        "question": question,
        "answer": answer,
        "sources": unique_sources,
        "provider": provider,
        "model": active_model,
        "telemetry": telemetry,
        "error": None
    }


def generate_answer(question: str, retriever: KnowledgeBaseRetriever) -> str:
    """
    Generate an answer to a nursing query using the configured LLM provider.

    Preserves 100% backward compatibility:
    generate_answer(question, retriever) -> str
    """
    res = generate_answer_detailed(question, retriever)
    answer = res["answer"]
    sources = res.get("sources", [])

    print("\nGenerated answer:\n" + answer)
    if sources:
        print("\nRetrieved source files:")
        for source in sources:
            print(f"- {source}")

    return answer


if __name__ == "__main__":
    retriever = KnowledgeBaseRetriever()

    active_provider = os.getenv("LLM_PROVIDER", LLM_PROVIDER).strip().lower()
    active_model = os.getenv("OPENAI_MODEL", OPENAI_MODEL) if active_provider == "openai" else OLLAMA_MODEL
    print(f"\nNursing RAG chatbot is ready! [Provider: {active_provider} | Model: {active_model} | Fallback: {LLM_FALLBACK_ENABLED}]")
    print("Type 'exit' to stop.")

    while True:
        try:
            question = input("\nAsk a nursing question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nChatbot stopped.")
            break

        if question.lower() in ("exit", "quit"):
            print("Chatbot stopped.")
            break

        if not question:
            continue

        try:
            generate_answer(question, retriever)
        except Exception as error:
            print(f"Error: {error}")

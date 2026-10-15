
import requests

from retriever import KnowledgeBaseRetriever

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


def generate_answer(question, retriever):
    # Step 1: Normalize the user's input
    normalized_question = (
        question.lower().strip().rstrip("!.,? ")
    )

    # Step 2: Handle greetings without RAG
    greetings = {
        "hi",
        "hii",
        "hiii",
        "hello",
        "hey",
        "heyy",
        "good morning",
        "good afternoon",
        "good evening",
        "vanakkam",
    }

    if normalized_question in greetings:
        answer = (
            "Hello! Welcome to the Nursing Career Assistant. "
            "I can help you explore nursing courses, eligibility, "
            "career opportunities, colleges, admissions, and "
            "higher studies. How can I help you today?"
        )

        print("\nGenerated answer:")
        print(answer)
        return answer

    # Step 3: Handle common conversational messages without RAG
    casual_responses = {
        "how are you": (
            "I'm doing well, thank you! I'm ready to help you "
            "explore nursing courses and career opportunities. "
            "How can I help you today?"
        ),
        "how are you doing": (
            "I'm ready to help! What would you like to know "
            "about nursing?"
        ),
        "what's up": (
            "I'm here and ready to help with nursing-related "
            "questions. What would you like to explore?"
        ),
        "thank you": (
            "You're welcome! Feel free to ask me another "
            "nursing-related question."
        ),
        "thanks": (
            "You're welcome! How else can I help you?"
        ),
        "bye": (
            "Goodbye! Feel free to return whenever you have "
            "questions about nursing education or careers."
        ),
        "goodbye": (
            "Goodbye! Best wishes for your learning journey."
        ),
        "who are you": (
            "I'm a Nursing Career Assistant designed to help "
            "you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "what can you do": (
            "I can help you explore nursing courses, admission "
            "eligibility, career pathways, higher studies, "
            "and nursing-related opportunities using the "
            "available knowledge base."
        ),
    }

    if normalized_question in casual_responses:
        answer = casual_responses[normalized_question]

        print("\nGenerated answer:")
        print(answer)
        return answer

    # Step 4: Retrieve and rerank nursing passages
    print("\nSearching nursing knowledge base...")

    results = retriever.search(question)

    if not results:
        answer = (
            "The available information does not establish "
            "the answer."
        )
        print("\nGenerated answer:")
        print(answer)
        return answer

    # Step 5: Build context from retrieved passages
    context_parts = []
    sources = []

    for index, result in enumerate(results, start=1):
        metadata = result.get("metadata") or {}

        source_file = metadata.get(
            "source_file", "Unknown source"
        )

        context_parts.append(
            f"[Source {index}: {source_file}]\n"
            f"{result['text']}"
        )

        sources.append(source_file)

    context = "\n\n".join(context_parts)

    print(f"Retrieved {len(results)} passages.")

    # Diagnostic output
    print("\n========== CONTEXT SENT TO QWEN ==========")
    print(context)
    print("==========================================\n")

    # Step 6: Build the nursing-specific prompt
    prompt = f"""
You are a nursing career information assistant.

Answer the user's question using the supplied context.

Instructions:
1. Identify the passages most relevant to the question.
2. For qualification-specific questions, prioritize
   records matching the requested qualification.
3. Use only facts supported by the relevant passages.
4. Do not invent career roles, eligibility rules, salaries,
   admission requirements, or programme durations.
5. Do not confuse career roles with higher-study programmes.
6. If the context does not establish the answer, explain
   that the available information is insufficient.
7. Give a clear, concise answer.
8. Cite supporting passages using labels such as [Source 1].
9. Only cite sources that support the statements made.
10. Do not treat unverified claims as established facts.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    # Step 7: Send the prompt to Ollama
    print("Generating answer with local Qwen model...")

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 400,
            },
        },
        timeout=180,
    )

    print("HTTP status:", response.status_code)
    response.raise_for_status()

    # Step 8: Extract the generated answer
    data = response.json()
    answer = data.get("response", "").strip()

    if not answer:
        raise RuntimeError(
            f"Ollama returned no generated answer: {data}"
        )

    # Step 9: Display the answer and retrieved sources
    print("\nGenerated answer:")
    print(answer)

    print("\nRetrieved source files:")
    for source in dict.fromkeys(sources):
        print(f"- {source}")

    return answer


if __name__ == "__main__":
    retriever = KnowledgeBaseRetriever()

    print("\nNursing RAG chatbot is ready!")
    print("Type 'exit' to stop.")

    while True:
        question = input(
            "\nAsk a nursing question: "
        ).strip()

        if question.lower() in ("exit", "quit"):
            print("Chatbot stopped.")
            break

        if not question:
            continue

        try:
            generate_answer(question, retriever)

        except requests.RequestException as error:
            print(f"Ollama request failed: {error}")

        except Exception as error:
            print(f"Error: {error}")

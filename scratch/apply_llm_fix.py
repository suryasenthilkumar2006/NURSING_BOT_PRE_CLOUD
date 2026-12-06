import re
from pathlib import Path

p = Path("llm.py")
content = p.read_text(encoding="utf-8")

# Add import re
if "import re\n" not in content and "import re\r\n" not in content:
    content = content.replace("import requests", "import re\nimport requests")

# Helper function
normalize_func = '''
def normalize_conversational_text(text: str) -> str:
    """
    Robust text normalization for greeting and conversational intent matching:
    - Lowercase
    - Strip leading and trailing whitespace
    - Strip internal and boundary punctuation (. , ! ? ; : ' " ` ~ ^ * _ -)
    - Normalize repeated spaces to a single space
    """
    if not isinstance(text, str):
        return ""
    cleaned = text.lower().strip()
    cleaned = re.sub(r"[!.,?\\"';:()\\[\\]{}~`^#$@*\\/\\\\_-]+", " ", cleaned)
    cleaned = re.sub(r"\\s+", " ", cleaned).strip()
    return cleaned
'''

if "def normalize_conversational_text" not in content:
    content = content.replace(
        "def generate_answer_detailed(question: str, retriever: KnowledgeBaseRetriever) -> Dict[str, Any]:",
        normalize_func + "\ndef generate_answer_detailed(question: str, retriever: KnowledgeBaseRetriever) -> Dict[str, Any]:"
    )

old_normalization = """    # Step 1: Normalize user input
    normalized_question = question.lower().strip().rstrip("!.,? ")

    # Step 2: Handle greetings without RAG
    greetings = {
        "hi", "hii", "hiii", "hello", "hey", "heyy",
        "good morning", "good afternoon", "good evening", "vanakkam"
    }"""

new_normalization = """    # Step 1: Robust normalization of user input
    normalized_question = normalize_conversational_text(question)

    # Step 2: Handle greetings without RAG
    greetings = {
        "hi", "hii", "hiii", "hello", "hey", "heyy",
        "good morning", "good afternoon", "good evening",
        "vanakkam", "namaste", "greetings"
    }"""

content = content.replace(old_normalization.replace("\r\n", "\n"), new_normalization)
content = content.replace(old_normalization.replace("\n", "\r\n"), new_normalization.replace("\n", "\r\n"))

# Replace casual_responses block
old_casual = """    casual_responses = {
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
    }"""

new_casual = """    casual_responses = {
        "how are you": (
            "I'm doing well, thank you! I'm ready to help you explore nursing courses and career opportunities. "
            "How can I help you today?"
        ),
        "how are you doing": (
            "I'm doing well, thank you! I'm ready to help you explore nursing courses and career opportunities. "
            "How can I help you today?"
        ),
        "how r u": (
            "I'm doing well, thank you! I'm ready to help you explore nursing courses and career opportunities. "
            "How can I help you today?"
        ),
        "what's up": "I'm here and ready to help with nursing-related questions. What would you like to explore?",
        "whats up": "I'm here and ready to help with nursing-related questions. What would you like to explore?",
        "thank you": "You're welcome! Feel free to ask me another nursing-related question.",
        "thanks": "You're welcome! How else can I help you?",
        "thank you so much": "You're welcome! Feel free to ask me another nursing-related question.",
        "thanks a lot": "You're welcome! How else can I help you?",
        "bye": "Goodbye! Feel free to return whenever you have questions about nursing education or careers.",
        "goodbye": "Goodbye! Best wishes for your learning journey.",
        "who are you": (
            "I'm a Nursing Career Assistant designed to help you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "what are you": (
            "I'm a Nursing Career Assistant designed to help you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "who r you": (
            "I'm a Nursing Career Assistant designed to help you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "tell me about yourself": (
            "I'm a Nursing Career Assistant designed to help you explore nursing education, eligibility, "
            "career opportunities, and higher studies."
        ),
        "what is your name": (
            "I'm the Nursing Career Assistant, an evidence-grounded advisor for Tamil Nadu and All-India nursing pathways."
        ),
        "what can you do": (
            "I can help you explore nursing courses, admission eligibility, career pathways, higher studies, "
            "and seat vacancies using the available knowledge base."
        ),
        "how can you help me": (
            "I can help you explore nursing courses, admission eligibility, career pathways, higher studies, "
            "and seat vacancies using the available knowledge base."
        ),
        "how can you help": (
            "I can help you explore nursing courses, admission eligibility, career pathways, higher studies, "
            "and seat vacancies using the available knowledge base."
        ),
        "what do you do": (
            "I can help you explore nursing courses, admission eligibility, career pathways, higher studies, "
            "and seat vacancies using the available knowledge base."
        ),
    }"""

content = content.replace(old_casual.replace("\r\n", "\n"), new_casual)
content = content.replace(old_casual.replace("\n", "\r\n"), new_casual.replace("\n", "\r\n"))

p.write_text(content, encoding="utf-8")
print("Updated llm.py successfully.")

import os
import sys
PROJECT_DIR = r"D:\NURSING CHATBOT"
sys.path.insert(0, PROJECT_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_DIR, ".env"))

import llm
from retriever import KnowledgeBaseRetriever
from web_search import TavilySearchEngine

retriever = KnowledgeBaseRetriever(backend="chroma")
search_engine = TavilySearchEngine()

q = "What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?"
rag_q = "What is the eligibility for M.Sc Nursing"

# Execute web search
web_res = search_engine.search(q, max_results=3)
results = web_res["results"]

print("Top web result title:", results[0]["title"])
print("Top web result domain:", results[0]["domain"])

# Generate answer with rag_q as search_query
llm_res = llm.generate_answer_detailed(
    q,
    retriever,
    search_query=rag_q,
    web_results=results,
    routing_mode="BOTH"
)

print("\n" + "="*50)
print("GENERATED ANSWER:")
print("="*50)
print(llm_res["answer"])


import sys
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
sys.path.insert(0, r"D:\NURSING CHATBOT")

import llm
from retriever import KnowledgeBaseRetriever
from web_search import TavilySearchEngine

retriever = KnowledgeBaseRetriever(backend="chroma")
search_engine = TavilySearchEngine()

q = "What are the latest Staff Nurse recruitment notifications in Tamil Nadu? Mention vacancies, eligibility and application deadlines."
res = search_engine.search(q, max_results=3)

detailed = llm.generate_answer_detailed(q, retriever, web_results=res["results"], routing_mode="BOTH")
print("="*60)
print("TEST_FAIL_02 ANSWER:\n", detailed["answer"])
print("="*60)


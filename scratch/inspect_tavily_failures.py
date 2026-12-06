import os
import json
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

queries = [
    "What is the latest B.Sc Nursing counselling schedule for Tamil Nadu 2026–27?",
    "site:tnmedicalselection.net B.Sc Nursing counselling schedule 2026",
    "site:tnmedicalselection.net tentative schedule B.Sc Nursing stray vacancy round 2026",
    "site:tnmedicalselection.net M.Sc Nursing tentative schedule 2026 round 3",
    "What are the latest Staff Nurse recruitment notifications in Tamil Nadu? Mention vacancies, eligibility and application deadlines.",
    "site:nhm.tn.gov.in OR site:mrb.tn.gov.in Staff Nurse recruitment 2026 notification eligibility DGNM"
]

for q in queries:
    print("=" * 80)
    print("QUERY:", q)
    try:
        res = client.search(q, max_results=3, search_depth="advanced", include_raw_content=True)
        for r in res.get("results", []):
            print(f"  TITLE: {r.get('title')}")
            print(f"  URL: {r.get('url')}")
            print(f"  PUBLISHED: {r.get('published_date')}")
            snippet = (r.get("content") or "")[:200].replace("\n", " ")
            print(f"  SNIPPET: {snippet}")
            raw = (r.get("raw_content") or "")[:200].replace("\n", " ")
            print(f"  RAW: {raw}")
            print("-" * 40)
    except Exception as e:
        print("ERROR:", e)

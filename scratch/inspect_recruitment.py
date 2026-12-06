import os
from dotenv import load_dotenv
load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

queries = [
    "site:nhm.tn.gov.in Staff Nurse recruitment 2026 notification",
    "site:nhm.tn.gov.in Staff Nurse 4724 vacancies",
    "site:mrb.tn.gov.in Staff Nurse notification 2026",
    "Tamil Nadu NHM Staff Nurse recruitment 2026 notification pdf eligibility DGNM 4724 vacancies"
]

for q in queries:
    print("=" * 80)
    print("QUERY:", q)
    res = client.search(q, search_depth="advanced", max_results=3, include_raw_content=True)
    for r in res.get("results", []):
        print("  TITLE:", r.get("title"))
        print("  URL:", r.get("url"))
        raw = r.get("raw_content") or r.get("content") or ""
        print("  CONTENT PREVIEW:\n", raw[:1200].replace("\n", " "))
        print("-" * 40)

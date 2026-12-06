import os
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

queries = [
    'site:nic.in "District Health Society" "Staff Nurse" Tamil Nadu 2026',
    'site:tn.gov.in "Staff Nurse" "District Health Society"',
    'site:nhm.tn.gov.in Staff Nurse DIPR 2026',
    'site:mrb.tn.gov.in Staff Nurse 2026'
]

for q in queries:
    print("=" * 60)
    print("QUERY:", q)
    try:
        res = client.search(q, search_depth="advanced", max_results=2, include_raw_content=True)
        for r in res.get("results", []):
            print("TITLE:", r.get("title"))
            print("URL:", r.get("url"))
            print("SNIPPET:", (r.get("content") or "")[:200])
    except Exception as e:
        print("ERROR:", e)

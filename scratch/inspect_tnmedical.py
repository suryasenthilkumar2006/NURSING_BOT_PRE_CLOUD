import os
from dotenv import load_dotenv
load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# Let's search specifically on tnmedicalselection.net for B.Sc Nursing and M.Sc Nursing notifications
res = client.search(
    "site:tnmedicalselection.net B.Sc Nursing stray vacancy round schedule 2026",
    search_depth="advanced",
    max_results=5,
    include_raw_content=True
)

for r in res.get("results", []):
    print("=" * 80)
    print("TITLE:", r.get("title"))
    print("URL:", r.get("url"))
    raw = r.get("raw_content") or r.get("content") or ""
    print("CONTENT LENGTH:", len(raw))
    print("CONTENT PREVIEW:\n", raw[:2000])

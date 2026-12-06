import os
import re
from urllib.parse import urljoin
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# 1. Search tnmedicalselection.net for B.Sc Nursing
res = client.search(
    "site:tnmedicalselection.net B.Sc Nursing counselling schedule 2026-2027",
    search_depth="advanced",
    max_results=3,
    include_raw_content=True
)

pdf_urls_to_extract = []
for r in res.get("results", []):
    raw = r.get("raw_content") or ""
    # Find markdown links matching B.Sc or M.Sc nursing
    matches = re.findall(r'\[([^\]]*?(?:B\s*SC|B\.Sc|M\.Sc|Nursing)[^\]]*?)\]\((news/[0-9]+\.pdf)\)', raw, re.IGNORECASE)
    for title, rel_path in matches:
        full_url = f"https://tnmedicalselection.net/{rel_path}"
        print(f"Found PDF link: '{title}' -> {full_url}")
        pdf_urls_to_extract.append((title, full_url))

# Dedup
pdf_urls_to_extract = list({u[1]: u for u in pdf_urls_to_extract}.values())
print("Unique PDFs:", pdf_urls_to_extract)

if pdf_urls_to_extract:
    urls = [u[1] for u in pdf_urls_to_extract[:3]]
    ext_res = client.extract(urls=urls)
    for r in ext_res.get("results", []):
        print("="*60)
        print("EXTRACTED PDF URL:", r.get("url"))
        content = r.get("raw_content") or ""
        print("CONTENT PREVIEW:\n", content[:600])

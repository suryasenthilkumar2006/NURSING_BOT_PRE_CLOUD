import os
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def parse_tn_date(filename):
    m = re.search(r"(\d{2})(\d{2})(\d{4})\d+\.pdf", filename)
    if m:
        d, m, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime(y, m, d)
        except:
            return datetime(1970, 1, 1)
    return datetime(1970, 1, 1)

def rank_pdf_links(pdf_tuples, query):
    scored = []
    q_lower = query.lower()
    for title, url in pdf_tuples:
        t_upper = title.upper()
        score = 0
        dt = parse_tn_date(url)
        
        # Priority for schedules
        if "SCHEDULE" in t_upper:
            score += 100
        if "COUNSELLING" in t_upper or "COUNSELING" in t_upper:
            score += 50
        if "STRAY" in t_upper:
            score += 60  # Stray round is latest
        if "ROUND 3" in t_upper or "ROUND III" in t_upper:
            score += 40
            
        # Timestamp addition (normalized)
        score += dt.timestamp() / 86400.0  # adds ~1 per day
        scored.append((score, dt, title, url))
        
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored

# Test for B.Sc
res = client.search("site:tnmedicalselection.net B.Sc Nursing counselling schedule 2026", search_depth="advanced", max_results=3, include_raw_content=True)
pdf_tuples = []
for r in res.get("results", []):
    raw = r.get("raw_content") or ""
    matches = re.findall(r'\[([^\]]*?(?:B\s*SC|B\.Sc)[^\]]*?Nursing[^\]]*?)\]\((news/[0-9]+\.pdf)\)', raw, re.IGNORECASE)
    for title, rel_path in matches:
        full_url = f"https://tnmedicalselection.net/{rel_path}"
        pdf_tuples.append((title.strip(), full_url))

pdf_tuples = list({u[1]: u for u in pdf_tuples}.values())
ranked = rank_pdf_links(pdf_tuples, "B.Sc Nursing counselling schedule")
print("Top 3 B.Sc PDFs:")
for s, dt, t, u in ranked[:3]:
    print(f"  Score: {s:.1f} | Date: {dt.strftime('%d-%m-%Y')} | Title: {t} | URL: {u}")

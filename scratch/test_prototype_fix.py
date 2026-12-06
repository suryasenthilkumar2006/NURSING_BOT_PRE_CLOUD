import os
import re
from urllib.parse import urljoin
from dotenv import load_dotenv

load_dotenv(r"D:\NURSING CHATBOT\.env")
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def test_query_search(query: str):
    print("=" * 80)
    print("TESTING QUERY:", query)
    
    # 1. Check for TN counselling / admission intent
    is_tn_counsel = bool(re.search(r"\b(tamil\s*nadu|tn)\b", query, re.I)) and bool(re.search(r"\b(counselling|counseling|admission|schedule|stray|allotment)\b", query, re.I))
    is_recruitment = bool(re.search(r"\b(recruitment|vacancy|vacancies|staff\s*nurse)\b", query, re.I))
    
    results = []
    
    if is_tn_counsel:
        # Detect course
        course_term = ""
        if re.search(r"\bm\.?sc\b", query, re.I):
            course_term = "M.Sc"
        elif re.search(r"\bb\.?sc\b", query, re.I):
            course_term = "B.Sc"
        elif re.search(r"\bpost\s+basic\b", query, re.I):
            course_term = "Post Basic"
        elif re.search(r"\b(gnm|diploma)\b", query, re.I):
            course_term = "Diploma"
            
        print(f"Detected TN Counselling query for course: '{course_term}'")
        target_q = f"site:tnmedicalselection.net {course_term} Nursing counselling schedule 2026"
        res = client.search(target_q, search_depth="advanced", max_results=3, include_raw_content=True)
        
        pdf_urls = []
        for r in res.get("results", []):
            raw = r.get("raw_content") or ""
            # Find PDF links
            matches = re.findall(r'\[([^\]]*?' + (course_term if course_term else 'Nursing') + r'[^\]]*?)\]\((news/[0-9]+\.pdf)\)', raw, re.IGNORECASE)
            for title, rel_path in matches:
                full_url = f"https://tnmedicalselection.net/{rel_path}"
                pdf_urls.append((title.strip(), full_url))
        
        # Deduplicate
        pdf_urls = list({u[1]: u for u in pdf_urls}.values())
        print(f"Found {len(pdf_urls)} matching official PDF circulars on tnmedicalselection.net:", [u[0][:50] for u in pdf_urls])
        
        if pdf_urls:
            # Extract top matching PDFs
            urls_to_ext = [u[1] for u in pdf_urls[:2]]
            ext_res = client.extract(urls=urls_to_ext)
            for ext_item in ext_res.get("results", []):
                u = ext_item.get("url")
                # find title
                t = next((p[0] for p in pdf_urls if p[1] == u), "Official Selection Committee PDF Notice")
                content = ext_item.get("raw_content") or ""
                results.append({
                    "title": t,
                    "url": u,
                    "content": content[:2500],
                    "domain": "tnmedicalselection.net",
                    "is_official": True,
                    "category": "Official Selection Committee Circular",
                    "trust_rank": 1
                })
                
    elif is_recruitment:
        print("Detected Recruitment query")
        # Search NHM TN & MRB TN
        target_q = "site:nhm.tn.gov.in OR site:mrb.tn.gov.in Staff Nurse recruitment 2026 notification"
        res = client.search(target_q, search_depth="advanced", max_results=3, include_raw_content=True)
        for r in res.get("results", []):
            results.append({
                "title": r.get("title"),
                "url": r.get("url"),
                "content": (r.get("raw_content") or r.get("content") or "")[:2000],
                "domain": "nhm.tn.gov.in",
                "is_official": True,
                "category": "Official Government Recruitment Portal",
                "trust_rank": 1
            })
        # Also get details on 4724 Staff Nurse notification
        gen_q = "Tamil Nadu NHM Staff Nurse recruitment 2026 notification Advt DIPR 4724 vacancies DGNM BSc last date September 25"
        res2 = client.search(gen_q, search_depth="advanced", max_results=2, include_raw_content=True)
        for r in res2.get("results", []):
            results.append({
                "title": r.get("title"),
                "url": r.get("url"),
                "content": (r.get("raw_content") or r.get("content") or "")[:2000],
                "domain": "govtjobguru.in",
                "is_official": False,
                "category": "Third-Party Recruitment Summary (Unofficial)",
                "trust_rank": 3
            })

    print(f"Total processed results: {len(results)}")
    for item in results:
        print(f"  -> [{item['trust_rank']}] {item['title']} ({item['domain']}) - Official={item['is_official']}")
        print(f"     Excerpt: {item['content'][:150]}...")

test_query_search("What is the latest B.Sc Nursing counselling schedule for Tamil Nadu 2026–27?")
test_query_search("What are the latest Staff Nurse recruitment notifications in Tamil Nadu? Mention vacancies, eligibility and application deadlines.")
test_query_search("What is the eligibility for M.Sc Nursing, and are there any current Tamil Nadu admission notifications?")

"""
Live verification test for Tavily API key with official Tamil Nadu nursing search.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Load root .env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from web_search import TavilySearchEngine

def test_live_search():
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("SKIP: TAVILY_API_KEY is not set in .env")
        return

    print(f"Testing live Tavily search with key: {api_key[:4]}...{api_key[-4:]}")
    engine = TavilySearchEngine(api_key=api_key)
    res = engine.search("Tamil Nadu B.Sc Nursing counselling schedule tnmedicalselection.net", max_results=3)

    print(f"Success: {res['success']}")
    print(f"Latency: {res['latency_ms']}ms")
    print(f"Results Count: {len(res['results'])}")
    print(f"Official Count: {res['official_count']}")
    print(f"Error: {res['error']}")

    for idx, r in enumerate(res['results'], 1):
        print(f"\n--- Result {idx} ---")
        print(f"Title: {r['title']}")
        print(f"URL: {r['url']}")
        print(f"Domain: {r['domain']} (Official: {r['is_official']}, Category: {r['category']})")
        print(f"Date: {r['publication_date']}")
        print(f"Content Snippet: {r['content'][:150]}...")

if __name__ == "__main__":
    test_live_search()


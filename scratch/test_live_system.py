import urllib.request
import json

print("--- Testing Frontend on http://127.0.0.1:5173 ---")
try:
    with urllib.request.urlopen("http://127.0.0.1:5173", timeout=3) as res:
        print(f"Frontend Status: {res.status} {res.reason}")
        body = res.read().decode("utf-8")
        print(f"HTML snippet: {body[:150]}...")
except Exception as e:
    print(f"Frontend Error: {e}")

print("\n--- Testing Backend Health on http://127.0.0.1:8000/api/health ---")
try:
    with urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=3) as res:
        print(f"Backend Status: {res.status}")
        print("Payload:", json.loads(res.read().decode("utf-8")))
except Exception as e:
    print(f"Backend Error: {e}")

print("\n--- Testing Database Health on http://127.0.0.1:8000/api/database/health ---")
try:
    with urllib.request.urlopen("http://127.0.0.1:8000/api/database/health", timeout=3) as res:
        print(f"DB Health Status: {res.status}")
        print("Payload:", json.loads(res.read().decode("utf-8")))
except Exception as e:
    print(f"DB Health Error: {e}")

print("\n--- Testing System Info on http://127.0.0.1:8000/api/info ---")
try:
    with urllib.request.urlopen("http://127.0.0.1:8000/api/info", timeout=3) as res:
        print(f"Info Status: {res.status}")
        print("Payload:", json.loads(res.read().decode("utf-8")))
except Exception as e:
    print(f"Info Error: {e}")


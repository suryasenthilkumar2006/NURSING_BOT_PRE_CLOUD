import requests
import json

BASE_URL = "http://127.0.0.1:8000"

q1 = "Is an Arts student eligible for GNM in Tamil Nadu?"
resp1 = requests.post(f"{BASE_URL}/api/chat", json={"question": q1, "session_id": "test_arts_elig"}, timeout=60)
print(f"[{q1}]:")
if resp1.status_code == 200:
    data1 = resp1.json()
    print("Sources:", data1.get("sources"))
    print("Answer:", data1.get("answer"))
else:
    print("Error:", resp1.text)

q2 = "Can an Arts student apply for GNM in Tamil Nadu?"
resp2 = requests.post(f"{BASE_URL}/api/chat", json={"question": q2, "session_id": "test_arts_apply"}, timeout=60)
print(f"\n[{q2}]:")
if resp2.status_code == 200:
    data2 = resp2.json()
    print("Sources:", data2.get("sources"))
    print("Answer:", data2.get("answer"))
else:
    print("Error:", resp2.text)


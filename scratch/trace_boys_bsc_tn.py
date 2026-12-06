import requests
import json

BASE_URL = "http://127.0.0.1:8000"

query = "Can a boy study B.Sc Nursing in Tamil Nadu?"
resp = requests.post(
    f"{BASE_URL}/api/chat",
    json={"question": query, "session_id": "test_boys_bsc_tn"},
    timeout=60
)
if resp.status_code == 200:
    data = resp.json()
    print("Query:", query)
    print("Sources:", data.get("sources"))
    print("Answer:\n", data.get("answer"))
else:
    print("Error:", resp.text)


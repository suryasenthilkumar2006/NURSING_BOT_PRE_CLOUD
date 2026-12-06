import urllib.request
import urllib.error
import json

try:
    with urllib.request.urlopen('http://127.0.0.1:8000/api/health') as h:
        print("Health status:", h.status, h.read().decode())
except Exception as e:
    print("Health error:", e)

req = urllib.request.Request(
    'http://127.0.0.1:8000/api/chat',
    data=json.dumps({"question": "hello"}).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req) as res:
        print("Chat status:", res.status)
        print("Chat body:", res.read().decode())
except urllib.error.HTTPError as e:
    print("Chat HTTPError code:", e.code)
    print("Chat HTTPError body:", e.read().decode())
except Exception as e:
    print("Other error:", e)

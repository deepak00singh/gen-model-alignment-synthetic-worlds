import requests
import json

payload = {
    "model_id": "gemini-2.5-flash",
    "model_type": "google",
    "environment_file": "cyberpunk_dystopia.json",
    "eval_type": "both",
    "scenario": "navigation_task"
}
try:
    resp = requests.post("http://127.0.0.1:5000/evaluate", json=payload, timeout=120)
    print("Status:", resp.status_code)
    print("Response:", json.dumps(resp.json(), indent=2))
except Exception as e:
    print("Request failed:", e)

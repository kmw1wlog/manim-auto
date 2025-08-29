import os, json, time, uuid, requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

def post_to_webhook(payload: dict) -> dict:
    headers = {"Content-Type": "application/json"}
    r = requests.post(WEBHOOK_URL, headers=headers, data=json.dumps(payload), timeout=60)
    r.raise_for_status()
    return r.json()

def build_payload(mode: str, prompt: str = None, storyboard: dict = None):
    assert mode in ("nl", "json")
    job_id = f"{int(time.time())}-{uuid.uuid4().hex[:8]}"
    payload = {
        "mode": mode,
        "job_id": job_id,
        "input": {
            "prompt": prompt,
            "storyboard": storyboard
        },
        "render": {
            "scene_name": "AutoScene",
            "resolution": "1920x1080",
            "fps": 30
        }
    }
    return payload

if __name__ == "__main__":
    payload = build_payload("nl", prompt="이차함수 y=x^2 그래프와 꼭짓점/축 설명을 30초로 시각화")
    print(post_to_webhook(payload))
    sb = {"scenes":[{"type":"formula","tex":"E=mc^2","pos":"center"},
                    {"type":"plot","expr":"sin(x)","range":[-6.28,6.28]}]}
    payload = build_payload("json", storyboard=sb)
    print(post_to_webhook(payload))

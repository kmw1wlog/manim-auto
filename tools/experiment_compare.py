import json, subprocess, time
from pathlib import Path
from send_webhook import build_payload, post_to_webhook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "media" / "experiments"
OUT.mkdir(parents=True, exist_ok=True)

def one_run(mode, prompt=None, storyboard=None):
    payload = build_payload(mode, prompt=prompt, storyboard=storyboard)
    resp = post_to_webhook(payload)
    p = subprocess.run(
        ["python", str(ROOT/"tools"/"render_from_response.py")],
        input=json.dumps(resp).encode(),
        capture_output=True
    )
    render = json.loads(p.stdout or b"{}")
    return resp, render

if __name__ == "__main__":
    prompt = "극한 정의와 예시(수열/함수) 핵심을 30초 안에 직관적으로 보여줘. 수식은 MathTex로."
    sb = {"scenes":[
        {"type":"formula","tex":"\\lim_{x\\to 0} \\frac{\\sin x}{x}=1"},
        {"type":"plot","expr":"sin(x)/x","range":[-10,10]}
    ]}
    nl_resp, nl_render = one_run("nl", prompt=prompt)
    json_resp, json_render = one_run("json", storyboard=sb)

    report = {
        "ts": int(time.time()),
        "nl": {"resp": nl_resp, "render": nl_render},
        "json": {"resp": json_resp, "render": json_render}
    }
    (OUT / f"report-{report['ts']}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("OK")

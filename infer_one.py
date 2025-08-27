import os, sys, json, re, time
from openai import OpenAI
from jsonschema import validate, ValidationError
from src.schema import STORYBOARD_SCHEMA

MODEL = os.getenv("OPENAI_MODEL") or "ft:gpt-4o-mini-2024-07-18:manion:manim-storyboard-clean:C8mXtd6F"

SYSTEM_MSG = (
    "You convert a YouTube math script into a strict Manim storyboard JSON.\n"
    "Hard constraints:\n"
    "- scenes: 4–6\n- each scene: 2–4 shots\n- every shot has manim_preset\n"
    "Fields: title, language, scenes[{id, title?, goal?, shots[{id, manim_preset, content?/description?/narration?}]}].\n"
    "Return JSON ONLY (no markdown)."
)

TEMPLATE = {
  "title": "Auto Storyboard",
  "language": "en",
  "scenes": [
    {"id":"S1","title":"","goal":"","shots":[
      {"id":"S1-1","manim_preset":"BULLET_POINTS","content":""},
      {"id":"S1-2","manim_preset":"BULLET_POINTS","content":""}
    ]},
    {"id":"S2","title":"","goal":"","shots":[
      {"id":"S2-1","manim_preset":"BULLET_POINTS","content":""},
      {"id":"S2-2","manim_preset":"BULLET_POINTS","content":""}
    ]},
    {"id":"S3","title":"","goal":"","shots":[
      {"id":"S3-1","manim_preset":"BULLET_POINTS","content":""},
      {"id":"S3-2","manim_preset":"BULLET_POINTS","content":""}
    ]},
    {"id":"S4","title":"","goal":"","shots":[
      {"id":"S4-1","manim_preset":"BULLET_POINTS","content":""},
      {"id":"S4-2","manim_preset":"BULLET_POINTS","content":""}
    ]}
  ]
}

REPAIR_HINT = (
    "Repair the JSON to satisfy ALL constraints exactly:\n"
    "• scenes: 4–6 total\n• each scene: 2–4 shots\n• every shot includes manim_preset\n"
    "Preserve meaning; restructure as needed. Return JSON only."
)

def _strip_fences(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^```(?:json)?\s*","", s, flags=re.I)
    s = re.sub(r"\s*```$","", s)
    return s.strip()

def _clamp_structure(data: dict) -> dict:
    """Force 4–6 scenes and 2–4 shots per scene."""
    scenes = data.get("scenes") or []
    # ensure list
    if not isinstance(scenes, list):
        scenes = []
    # pad or trim scenes
    if len(scenes) < 4:
        while len(scenes) < 4:
            scenes.append({"id": f"S{len(scenes)+1}", "title":"", "goal":"", "shots":[]})
    if len(scenes) > 6:
        scenes = scenes[:6]

    # fix each scene shots
    for i, s in enumerate(scenes, 1):
        shots = s.get("shots") or []
        # normalize shots to list of dicts with manim_preset/content
        norm = []
        for j, sh in enumerate(shots, 1):
            if not isinstance(sh, dict):
                sh = {"id": f"S{i}-{j}", "manim_preset":"BULLET_POINTS", "content": str(sh)}
            sh.setdefault("id", f"S{i}-{j}")
            sh.setdefault("manim_preset", "BULLET_POINTS")
            if not any(k in sh for k in ("content","description","narration","notes")):
                sh["content"] = ""
            norm.append(sh)
        shots = norm
        if len(shots) < 2:
            while len(shots) < 2:
                shots.append({"id": f"S{i}-{len(shots)+1}", "manim_preset":"BULLET_POINTS", "content": ""})
        if len(shots) > 4:
            shots = shots[:4]
        s.setdefault("id", f"S{i}")
        s.setdefault("title","")
        s.setdefault("goal","")
        s["shots"] = shots

    data["title"] = data.get("title") or "Auto Storyboard"
    data["language"] = data.get("language") or "en"
    data["scenes"] = scenes
    return data

def _schema_guard(data):
    validate(data, STORYBOARD_SCHEMA)
    scenes = data.get("scenes", [])
    if not (4 <= len(scenes) <= 6):
        raise ValidationError(f"scenes={len(scenes)} not in 4..6")
    for s in scenes:
        shots = s.get("shots", [])
        if not (2 <= len(shots) <= 4):
            raise ValidationError(f"shots={len(shots)} not in 2..4 for {s.get('id')}")
        for sh in shots:
            if not sh.get("manim_preset"):
                raise ValidationError(f"missing manim_preset in shot {sh.get('id')}")

def _call(client, messages):
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.1,
        seed=42,
        response_format={"type": "json_object"},
        messages=messages,
    )
    return resp.choices[0].message.content

def _sentences(text: str):
    parts = re.split(r'(?<=[\.\?\!])\s+|\n{2,}|\r\n{2,}', text.strip())
    return [p.strip() for p in parts if p.strip()]

def fallback_build(script_text: str) -> dict:
    sents = _sentences(script_text)
    if not sents:
        sents = ["Intro.", "Idea.", "Example.", "Conclusion."]
    target_scenes = min(6, max(4, (len(sents)+5)//6))
    chunks = []
    per_scene = max(2, min(4, (len(sents)+target_scenes-1)//target_scenes))
    for i in range(0, len(sents), per_scene):
        chunks.append(sents[i:i+per_scene])
    if len(chunks) < 4:
        while len(chunks) < 4:
            chunks.append(["(placeholder)","(placeholder)"])
    if len(chunks) > 6:
        chunks = chunks[:6]
    scenes = []
    for si, chunk in enumerate(chunks, 1):
        if len(chunk) < 2: chunk += ["(placeholder)"]
        if len(chunk) > 4: chunk = chunk[:4]
        shots = [{
            "id": f"S{si}-{ci+1}",
            "manim_preset": "BULLET_POINTS",
            "content": chunk[ci]
        } for ci in range(len(chunk))]
        scenes.append({"id": f"S{si}", "title":"", "goal":"", "shots": shots})
    data = {"title":"Auto Storyboard","language":"en","scenes":scenes}
    _schema_guard(data)
    return data

def convert(script_text: str, max_repairs: int = 8, debug_dir: str = "out/_debug", stem: str | None = None) -> dict:
    os.makedirs(debug_dir, exist_ok=True)
    client = OpenAI()

    raw = _call(client, [
        {"role":"system","content":SYSTEM_MSG},
        {"role":"user","content":script_text},
    ])

    for rep in range(max_repairs+1):
        if stem:
            with open(os.path.join(debug_dir, f"{stem}.rep{rep}.raw.json"), "w", encoding="utf-8") as w:
                w.write(raw)
        try:
            cleaned = _strip_fences(raw)
            data = json.loads(cleaned)
        except json.JSONDecodeError as je:
            raw = _call(client, [
                {"role":"system","content":SYSTEM_MSG},
                {"role":"user","content":REPAIR_HINT},
                {"role":"user","content":f"Fix invalid JSON (error: {je}). "
                                         f"Conform to TEMPLATE shape:\n{json.dumps(TEMPLATE)}\n\n"
                                         f"Broken text:\n{raw}"},
            ])
            continue

        # clamp then validate
        data = _clamp_structure(data)
        try:
            _schema_guard(data)
            return data
        except ValidationError as e:
            raw = _call(client, [
                {"role":"system","content":SYSTEM_MSG},
                {"role":"user","content":REPAIR_HINT},
                {"role":"user","content":f"Validation error: {e.message}\n"
                                         f"Conform to TEMPLATE, keep meaning:\n{json.dumps(TEMPLATE)}\n\n"
                                         f"Fix THIS JSON:\n{json.dumps(data, ensure_ascii=False)}"},
            ])

    # guaranteed local fallback (never raise)
    try:
        fb = fallback_build(script_text)
        if stem:
            with open(os.path.join(debug_dir, f"{stem}.fallback.json"), "w", encoding="utf-8") as w:
                json.dump(fb, w, ensure_ascii=False, indent=2)
        return fb
    except Exception as ex:
        # last resort: minimal valid object
        data = _clamp_structure({"title":"Auto Storyboard","language":"en","scenes":[]})
        return data

if __name__ == "__main__":
    # CLI: python infer_one.py --script path/to.txt
    import argparse, json
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True)
    args = parser.parse_args()
    with open(args.script, encoding="utf-8") as f:
        txt = f.read()
    stem = os.path.splitext(os.path.basename(args.script))[0]
    out_dir = "out"; os.makedirs(out_dir, exist_ok=True)
    data = convert(txt, stem=stem)
    out_path = os.path.join(out_dir, f"{stem}.json")
    with open(out_path, "w", encoding="utf-8") as w:
        json.dump(data, w, ensure_ascii=False, indent=2)
    print(f"✅ saved -> {out_path}")

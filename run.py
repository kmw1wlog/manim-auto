# run.py  (auto-repair version)
import json, sys
from openai import OpenAI
from jsonschema import validate, ValidationError

MODEL = "ft:gpt-4o-mini-2024-07-18:manion:manim-storyboard-clean:C8mXtd6F"
client = OpenAI()

STORYBOARD_SCHEMA = {
    "type": "object",
    "required": ["title", "language", "scenes"],
    "properties": {
        "title": {"type": "string"},
        "language": {"type": "string"},
        "scenes": {
            "type": "array",
            "minItems": 4,
            "maxItems": 6,
            "items": {
                "type": "object",
                "required": ["id", "shots"],
                "properties": {
                    "id": {"type": "string"},
                    "title": {"type": "string"},
                    "goal": {"type": "string"},
                    "shots": {
                        "type": "array",
                        "minItems": 2,
                        "maxItems": 4,
                        "items": {
                            "type": "object",
                            "required": ["id", "manim_preset"],
                            "properties": {
                                "id": {"type": "string"},
                                "shot_id": {"type": ["string","number"]},
                                "manim_preset": {"type": "string"},
                                "content": {"type": "string"},
                                "description": {"type": "string"},
                                "narration": {"type": "string"},
                                "notes": {"type": "string"},
                            },
                            "additionalProperties": True,
                        },
                    },
                },
                "additionalProperties": True,
            },
        },
    },
    "additionalProperties": True,
}

SYSTEM_MSG = (
    "You convert a YouTube math script into a strict Manim storyboard JSON. "
    "Output must be valid JSON and adhere to ALL constraints: "
    "4–6 scenes; each scene has 2–4 shots; each shot has manim_preset. "
    "Fields: title, language, scenes[ {id, title?, goal?, shots[ {id, manim_preset, content? or description? or narration?} ] } ]. "
    "Answer with JSON only (no markdown)."
)

SCRIPT = """<SCRIPT>
Give a short intro to derivatives, show x^2 example at x=1 and x=3,
then a stability demo for f(x)=1+1/x converging to φ,
and close with why 'transformational view' helps for multivariable calculus.
</SCRIPT>
requirements: 4~6 scenes, each 2~4 shots, manim_preset required, tone=mentor, pace=medium
"""

REPAIR_HINT = (
    "Repair the JSON to satisfy ALL constraints exactly: "
    "• scenes: 4–6 total (suggest 5: Intro; x^2 @ x=1 & 3; Transformational view; Stability of 1+1/x near φ; Conclusion)\n"
    "• each scene: 2–4 shots\n"
    "• every shot must include manim_preset\n"
    "• keep original intent/content; only restructure/split/merge as needed\n"
    "Return JSON only."
)

def call_model(messages):
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        seed=42,
        response_format={"type": "json_object"},
        messages=messages,
    )
    return resp.choices[0].message.content

def validate_or_raise(data: dict):
    validate(data, STORYBOARD_SCHEMA)
    # extra rule checks
    scenes = data.get("scenes", [])
    if not (4 <= len(scenes) <= 6):
        raise ValidationError(f"scenes count {len(scenes)} not in 4..6")
    for s in scenes:
        shots = s.get("shots", [])
        if not (2 <= len(shots) <= 4):
            raise ValidationError(f"shots count {len(shots)} not in 2..4 for scene {s.get('id')}")
        for sh in shots:
            if not sh.get("manim_preset"):
                raise ValidationError(f"missing manim_preset in shot {sh.get('id')}")

def request_json_storyboard(script_text: str, max_repairs: int = 2) -> dict:
    # 1st attempt
    messages = [
        {"role": "system", "content": SYSTEM_MSG},
        {"role": "user", "content": script_text},
    ]
    raw = call_model(messages)

    for attempt in range(max_repairs + 1):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # force repair with raw text
            raw = call_model([
                {"role":"system","content": SYSTEM_MSG},
                {"role":"user","content": REPAIR_HINT},
                {"role":"user","content": f"Invalid JSON text below. Fix it:\n\n{raw}"}
            ])
            continue
        try:
            validate_or_raise(data)
            return data
        except ValidationError as e:
            if attempt == max_repairs:
                print("❌ 최종 검증 실패:", e.message, file=sys.stderr)
                print("--- OUTPUT DUMP ---")
                print(json.dumps(data, ensure_ascii=False, indent=2))
                raise
            # ask the model to repair with explicit error + previous JSON
            raw = call_model([
                {"role":"system","content": SYSTEM_MSG},
                {"role":"user","content": REPAIR_HINT},
                {"role":"user","content": f"Validation error: {e.message}\n\nHere is your previous JSON. Fix it:\n{json.dumps(data, ensure_ascii=False)}"}
            ])
    raise SystemExit("Unexpected fallthrough")

if __name__ == "__main__":
    data = request_json_storyboard(SCRIPT, max_repairs=3)
    with open("out_storyboard.json","w",encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("✅ JSON OK -> out_storyboard.json")

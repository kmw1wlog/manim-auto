import os, re, json, glob, time
from openai import OpenAI
from jsonschema import validate
from src.schema import STORYBOARD_SCHEMA

client = OpenAI()
MODEL_ID = "gpt-4o-mini"   # 베이스 모델 (파인튜닝 전)

# 긴 출력에서 JSON만 강제로 추출
def force_json(text: str):
    m = re.search(r"```json\s*(\{.*\})\s*```", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    m = re.search(r"(\{.*\})", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    return json.loads(text)

# 누락/형식 보정
ALLOWED = {"TITLE_CARD","BULLET_POINTS","GEOM_DRAW","FORMULA_REVEAL","TRANSFORM","GRAPH_PLOT"}
def post_fix(sb: dict):
    sb = sb or {}
    sb.setdefault("title", "Auto Storyboard")
    sb.setdefault("language", "en")
    scenes = sb.get("scenes") or []
    if not isinstance(scenes, list):
        sb["scenes"] = []
        return sb

    for si, sc in enumerate(scenes):
        sc.setdefault("id", f"S{si+1}")
        sc.setdefault("goal", "")
        shots = sc.get("shots") or []
        if not isinstance(shots, list):
            sc["shots"] = []
            shots = sc["shots"]

        # 최소 2샷 강제
        while len(shots) < 2:
            shots.append({"id": f"{sc['id']}-{len(shots)+1}",
                          "narration": "",
                          "manim_preset": "BULLET_POINTS"})
        # 최대 4샷 컷
        if len(shots) > 4:
            sc["shots"] = shots[:4]; shots = sc["shots"]

        # 샷 보정
        for j, sh in enumerate(shots):
            sh.setdefault("id", f"{sc['id']}-{j+1}")
            sh.setdefault("narration", "")
            mp = sh.get("manim_preset") or "BULLET_POINTS"
            if mp not in ALLOWED:
                sh["manim_preset"] = "BULLET_POINTS"

    # 씬 수도 4~6 사이로 보정
    if len(scenes) < 4:
        # 마지막 씬을 복제해서 채움
        last = scenes[-1] if scenes else {"id":"S1","goal":"","shots":[{"id":"S1-1","narration":"","manim_preset":"BULLET_POINTS"},{"id":"S1-2","narration":"","manim_preset":"BULLET_POINTS"}]}
        while len(scenes) < 4:
            k = len(scenes) + 1
            sc_copy = json.loads(json.dumps(last))
            sc_copy["id"] = f"S{k}"
            scenes.append(sc_copy)
    if len(scenes) > 6:
        sb["scenes"] = scenes[:6]
    return sb

def make_label_for(script_txt: str, language_hint: str = "en") -> dict:
    system = (
        "너의 임무는 유튜브 수학 스크립트를 Manim 스토리보드(JSON)로 구조화하는 것이다. "
        "반드시 지정 스키마를 준수하고, 출력은 오직 JSON만 내라."
    )
    user = (
        f"<SCRIPT>\n{script_txt}\n</SCRIPT>\n"
        "요구사항: 4~6개 씬, 씬당 2~4샷, 각 샷에 manim_preset 필수, "
        f"language={language_hint}, tone=mentor, pace=medium"
    )
    resp = client.chat.completions.create(
        model=MODEL_ID,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ]
    )
    text = resp.choices[0].message.content
    sb = force_json(text)
    sb = post_fix(sb)

    # 스키마 검증
    validate(instance=sb, schema=STORYBOARD_SCHEMA)
    return sb

def main():
    os.makedirs("data/label", exist_ok=True)
    raw_files = sorted(glob.glob("data/raw/*.txt"))
    assert raw_files, "data/raw/*.txt 가 비어있음"

    # 파일 이름 → 라벨 파일 경로
    for i, path in enumerate(raw_files, 1):
        name = os.path.splitext(os.path.basename(path))[0]  # 예: 3 → 3.json
        outp = f"data/label/{name}.json"
        if os.path.exists(outp):
            print(f"[SKIP] 이미 존재: {outp}")
            continue
        script_txt = open(path, encoding="utf-8").read()

        # 언어 힌트 간단 추정(영문 알파 비율)
        letters = re.findall(r"[A-Za-z]", script_txt)
        language = "en" if len(letters) > len(script_txt)*0.2 else "ko"

        print(f"[MAKE] {name}.json  (lang={language})")
        sb = make_label_for(script_txt, language_hint=language)
        open(outp, "w", encoding="utf-8").write(json.dumps(sb, ensure_ascii=False, indent=2))
        time.sleep(0.3)  # 과도한 호출 간격 조절

    print("✅ 완료: data/label/*.json 생성")

if __name__ == "__main__":
    main()

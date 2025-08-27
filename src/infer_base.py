import json, re
from openai import OpenAI
from src.schema import STORYBOARD_SCHEMA

client = OpenAI()
MODEL_ID = "gpt-4o-mini"  # 베이스 모델 (파인튜닝 후엔 ft:... 로 교체)

def force_json(text: str):
    """
    모델 출력에서 JSON만 안전하게 추출.
    ```json ... ``` 블록이나 일반 텍스트에서 중괄호 매칭으로 파싱 시도.
    """
    # 1) 코드블록 우선
    m = re.search(r"```json\s*(\{.*\})\s*```", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    # 2) 첫 번째 { ... } 큰 블록 추출
    m = re.search(r"(\{.*\})", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    # 3) 그대로 시도
    return json.loads(text)

def main():
    script_txt = open("data/raw/putnam.txt", encoding="utf-8").read()

    system = (
        "너의 임무는 유튜브 수학 스크립트를 Manim 스토리보드(JSON)로 구조화하는 것이다. "
        "반드시 지정 스키마를 준수하고, 출력은 오직 JSON만 내라."
    )
    user = (
        f"<SCRIPT>\n{script_txt}\n</SCRIPT>\n"
        "요구사항: 5씬, 씬당 2~3샷, manim_preset 필수, tone=멘토, pace=중간"
    )

    resp = client.chat.completions.create(
        model=MODEL_ID,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
    )

    text = resp.choices[0].message.content
    sb = force_json(text)  # JSON 강제 파싱

    # (선택) 스키마 검증: 모델 출력이 스키마를 어겼는지 조기에 발견
    try:
        from jsonschema import validate
        validate(instance=sb, schema=STORYBOARD_SCHEMA)
    except Exception as e:
        print("⚠️ 스키마 검증 경고:", e)

    # 저장
    out_path = "out/putnam_storyboard.json"
    import os
    os.makedirs("out", exist_ok=True)
    open(out_path, "w", encoding="utf-8").write(json.dumps(sb, ensure_ascii=False, indent=2))
    print(f"✅ {out_path} 저장 완료")

if __name__ == "__main__":
    main()

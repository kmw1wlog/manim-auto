import os, json, glob, re, time, random
from openai import OpenAI

AUG_PER = int(os.getenv("AUG_PER") or "3")
SRC_DIR = "data/label"
OUT_DIR = "data/label_aug"
RAW_DIR = "data/raw"

os.makedirs(OUT_DIR, exist_ok=True)

client = OpenAI()

def paraphrase(text: str) -> str:
    text = text or ""
    if not text.strip():
        return text
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.7,
            messages=[
                {"role":"system","content":"You rewrite short narration lines in English to be semantically equivalent, concise, and friendly tone. Keep technical terms. Output only the rewritten line."},
                {"role":"user","content":text.strip()}
            ]
        )
        out = (resp.choices[0].message.content or "").strip()
        # 방어: 너무 짧거나 장난스런 출력이면 원문 유지
        if len(out) < 4: return text
        # 따옴표/백틱 제거
        out = re.sub(r'^[`"\']+|[`"\']+$','',out)
        return out
    except Exception:
        return text

def augment_one(sb: dict) -> dict:
    new = json.loads(json.dumps(sb, ensure_ascii=False))
    for sc in new.get("scenes", []):
        for sh in sc.get("shots", []):
            # manim_preset 없으면 기본값
            sh["manim_preset"] = (sh.get("manim_preset") or "BULLET_POINTS").strip()
            # narration 우선, 없으면 content 살짝 변형
            if sh.get("narration"):
                sh["narration"] = paraphrase(sh["narration"])
            elif sh.get("content"):
                sh["content"] = paraphrase(sh["content"])
    return new

def base_name(p):
    n = os.path.basename(p)
    return re.sub(r'__aug\d+','', os.path.splitext(n)[0])

def main():
    files = sorted(glob.glob(os.path.join(SRC_DIR, "*.json")))
    made = 0
    for fp in files:
        name = os.path.basename(fp)
        if "__aug" in name:  # 혹시 섞여 있으면 스킵
            continue
        with open(fp, encoding="utf-8") as f:
            sb = json.load(f)

        for i in range(1, AUG_PER+1):
            aug = augment_one(sb)
            out_name = f"{os.path.splitext(name)[0]}__aug{i}.json"
            out_path = os.path.join(OUT_DIR, out_name)
            with open(out_path, "w", encoding="utf-8") as w:
                json.dump(aug, w, ensure_ascii=False, indent=2)
            made += 1
            time.sleep(0.2)  # API 과속 방지

    print(f"✅ augmented: {made} files -> {OUT_DIR}")
    # 요약
    tot_src = len(files)
    tot_aug = len(glob.glob(os.path.join(OUT_DIR, "*.json")))
    print(f"source={tot_src}, augmented_total={tot_aug}")
if __name__ == "__main__":
    main()

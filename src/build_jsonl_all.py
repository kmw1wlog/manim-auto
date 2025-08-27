import os, json, glob, re, random, pathlib

LABEL_DIR = "data/label"
AUG_DIR   = "data/label_aug"
RAW_DIR   = "data/raw"
OUT_DIR   = "data/build"
os.makedirs(OUT_DIR, exist_ok=True)

def base_id(name:str)->str:
    name = os.path.splitext(os.path.basename(name))[0]
    return re.sub(r'__aug\d+$','', name)

def read_text(bid:str):
    p = os.path.join(RAW_DIR, f"{bid}.txt")
    if not os.path.exists(p):
        return None
    return open(p, encoding="utf-8").read()

def make_example(raw_txt:str, label_json:dict):
    system = "Your task is to convert a YouTube math narration into a Manim storyboard JSON strictly following the schema. Output JSON only."
    user   = f"<SCRIPT>\n{raw_txt}\n</SCRIPT>\nrequirements: 4~6 scenes, each 2~4 shots, manim_preset required, tone=mentor, pace=medium"
    assistant = json.dumps(label_json, ensure_ascii=False)
    return {"messages":[
        {"role":"system","content":system},
        {"role":"user","content":user},
        {"role":"assistant","content":assistant}
    ]}

def collect_paths():
    files = []
    files += glob.glob(os.path.join(LABEL_DIR, "*.json"))
    files += glob.glob(os.path.join(AUG_DIR,   "*.json"))
    # putnam.json 같은 예외는 raw가 없으면 자동 필터
    return sorted(files)

def main():
    paths = collect_paths()
    data = []
    skipped = []
    for p in paths:
        bid = base_id(p)
        raw = read_text(bid)
        if raw is None:
            skipped.append((p, "missing raw"))
            continue
        try:
            lbl = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            skipped.append((p, f"json error: {e}"))
            continue
        data.append(make_example(raw, lbl))

    random.Random(42).shuffle(data)
    n = len(data)
    k = max(1, int(n*0.8))
    train, val = data[:k], data[k:]

    with open(os.path.join(OUT_DIR, "train_all.jsonl"), "w", encoding="utf-8") as w:
        for ex in train: w.write(json.dumps(ex, ensure_ascii=False)+"\n")
    with open(os.path.join(OUT_DIR, "val_all.jsonl"), "w", encoding="utf-8") as w:
        for ex in val: w.write(json.dumps(ex, ensure_ascii=False)+"\n")

    print(f"✅ build done: {len(train)} train, {len(val)} val  -> {OUT_DIR}")
    if skipped:
        print(f"⚠️ skipped {len(skipped)}")
        for p,why in skipped[:10]:
            print(" -", p, "->", why)

if __name__ == "__main__":
    main()

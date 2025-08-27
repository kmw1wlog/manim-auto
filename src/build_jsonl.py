import json, glob, os
from jsonschema import validate
from src.schema import STORYBOARD_SCHEMA

SYSTEM = "너의 임무는 유튜브 수학 스크립트를 Manim 스토리보드(JSON)로 구조화하는 것이다. 반드시 지정 스키마를 준수하라."
USER_TMPL = "<SCRIPT>\n{script}\n</SCRIPT>\n요구사항: 4~6개 씬, 씬당 2~4샷, manim_preset 필수, tone=멘토, pace=중간"

def dump(fp, script_path, label_path):
    script = open(script_path,encoding="utf-8").read()
    gold = json.load(open(label_path,encoding="utf-8"))
    validate(instance=gold, schema=STORYBOARD_SCHEMA)
    sample = {
      "messages":[
        {"role":"system","content": SYSTEM},
        {"role":"user",  "content": USER_TMPL.format(script=script)},
        {"role":"assistant","content": json.dumps(gold, ensure_ascii=False)}
      ]
    }
    fp.write(json.dumps(sample, ensure_ascii=False)+"\n")

def main():
    os.makedirs("data/build", exist_ok=True)

    labels = sorted(glob.glob("data/label/*.json"))
    assert labels, "data/label/ 에 라벨 JSON을 최소 1개 이상 넣으세요."

    split = max(1, int(len(labels)*0.8))
    train_labels = labels[:split]
    val_labels   = labels[split:] or labels[-1:]

    with open("data/build/train.jsonl","w",encoding="utf-8") as ftrain, \
         open("data/build/val.jsonl","w",encoding="utf-8") as fval:
        for lab in train_labels:
            name = os.path.splitext(os.path.basename(lab))[0]
            rawp = f"data/raw/{name}.txt"
            if os.path.exists(rawp):
                dump(ftrain, rawp, lab)
        for lab in val_labels:
            name = os.path.splitext(os.path.basename(lab))[0]
            rawp = f"data/raw/{name}.txt"
            if os.path.exists(rawp):
                dump(fval, rawp, lab)

    print("✅ JSONL 생성 완료: data/build/train.jsonl, val.jsonl")

if __name__=="__main__":
    main()

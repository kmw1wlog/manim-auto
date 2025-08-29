import sys, json, os, re
from pathlib import Path

# 아주 단순 템플릿: TITLE + DERIVATION (+선택적 PLOT)
def to_storyboard(rec):
    title = (rec.get("topic") or "Math Problem")
    stmt  = rec.get("statement","").strip()
    steps = rec.get("solution_steps") or []   # 초기에 비어있을 수 있음
    # steps가 문자열이면 묶기
    norm_steps=[]
    for s in steps:
        if isinstance(s, dict): norm_steps.append(s)
        else: norm_steps.append({"tex": s})

    return {
      "title": title,
      "slug": rec["id"].replace(".pdf","").replace(" ","_"),
      "scenes": [
        {"title": "문제",
         "shots": [
           {"manim_preset":"TITLE","content":title},
           {"manim_preset":"TEXT","content":stmt}
         ]},
        {"title": "풀이",
         "shots": [
           {"manim_preset":"DERIVATION","steps": norm_steps or [{"tex":"해설 준비중"}]}
         ]}
      ]
    }

if __name__=="__main__":
    if len(sys.argv)<3:
        print("usage: python tools\\gen_storyboard.py <in.jsonl> <out_dir>")
        sys.exit(2)
    inj, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    with open(inj, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            sb  = to_storyboard(rec)
            path= Path(outdir)/f"{sb['slug']}.json"
            with open(path,"w",encoding="utf-8") as w:
                json.dump(sb,w,ensure_ascii=False,indent=2)
            print(path)

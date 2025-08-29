import sys, json, re, fitz, os

# 간단 패턴: "확인", 숫자①②③④, (1)(2)… 등으로 블럭 나누기
CHOICE = r"[①②③④⑤⑥]|(?:\(\d\))"
Q_SPLIT = r"(?:확인|문제|연습|예제)\s*\d*"

def extract(pdf_path, out_jsonl, out_pages_dir):
    os.makedirs(out_pages_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        # 1) 페이지 이미지 저장(필요 시)
        pix = page.get_pixmap(dpi=200)
        img_path = os.path.join(out_pages_dir, f"p{i+1:03}.png")
        pix.save(img_path)

        # 2) 페이지 텍스트
        text = page.get_text("text")
        text = re.sub(r"[ \t]+", " ", text).strip()

        # 3) 아주 단순: 'Q_SPLIT'으로 세그먼트 후보 나누기
        #    (초기엔 페이지 단위로 1~2문제만 들어있다는 가정)
        blocks = re.split(Q_SPLIT, text)
        # 빈값/짧은 것 제거
        blocks = [b.strip() for b in blocks if b and len(b.strip())>15]

        for bi, blk in enumerate(blocks):
            # 선택지 줄 단위 분리
            choices = re.findall(rf"({CHOICE}.*?)(?=$|{CHOICE})", blk)
            statement = blk
            # 선택지를 제거한 본문
            for c in choices:
                statement = statement.replace(c, "").strip()

            rec = {
                "id": f"{os.path.basename(pdf_path)}_p{i+1}_{bi+1}",
                "grade": "middle",
                "topic": "",
                "statement": statement,
                "choices": [c.strip() for c in choices] if choices else [],
                "answer": [],
                "solution_steps": [],
                "source_page_image": img_path
            }
            print(json.dumps(rec, ensure_ascii=False))
    doc.close()

if __name__ == "__main__":
    if len(sys.argv)<3:
        print("usage: python tools\\ingest_pdf.py <pdf> <out.jsonl>")
        sys.exit(2)
    pdf, outj = sys.argv[1], sys.argv[2]
    out_pages = "data/pages"
    from io import StringIO
    import subprocess, os
    data = []
    buf = []
    # stdout으로 찍은 json들을 파일에 저장
    with open(outj, "w", encoding="utf-8") as f:
        for line in extract.__code__.co_consts or []:  # dummy
            pass
    # 함수 직접 호출해서 stdout에 쓰기 대신 파일로
    # (간단하게 다시 열어서 write)
    doc = fitz.open(pdf)
    os.makedirs(out_pages, exist_ok=True)
    with open(outj, "w", encoding="utf-8") as w:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=200)
            img_path = os.path.join(out_pages, f"p{i+1:03}.png")
            pix.save(img_path)
            text = page.get_text("text")
            text = re.sub(r"[ \t]+", " ", text).strip()
            blocks = re.split(Q_SPLIT, text)
            blocks = [b.strip() for b in blocks if b and len(b.strip())>15]
            for bi, blk in enumerate(blocks):
                choices = re.findall(rf"({CHOICE}.*?)(?=$|{CHOICE})", blk)
                statement = blk
                for c in choices:
                    statement = statement.replace(c, "").strip()
                rec = {
                    "id": f"{os.path.basename(pdf)}_p{i+1}_{bi+1}",
                    "grade": "middle",
                    "topic": "",
                    "statement": statement,
                    "choices": [c.strip() for c in choices] if choices else [],
                    "answer": [],
                    "solution_steps": [],
                    "source_page_image": img_path
                }
                w.write(json.dumps(rec, ensure_ascii=False) + "\n")
    doc.close()

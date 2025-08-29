import sys, os, json, re, fitz, cv2, numpy as np, pytesseract
from pathlib import Path

# 윈도우 경로 지정(설치 위치 다르면 수정)
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_EXE):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE

LANG = "kor+eng"     # 한국어+영어
PSMS = [6, 4, 3, 11] # 문단/단락/스파스 등 시도

def ocr_image(img):
    """전처리 + 여러 psm 시도, 가장 긴 결과 반환"""
    h, w = img.shape[:2]
    # 그레이 & 샤프닝 & 이진화
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.fastNlMeansDenoising(g, None, 15, 7, 21)
    g = cv2.GaussianBlur(g, (3,3), 0)
    thr = cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 35, 11)
    best = ""
    for psm in PSMS:
        cfg = f"--oem 1 --psm {psm}"
        txt = pytesseract.image_to_string(thr, lang=LANG, config=cfg)
        txt = re.sub(r"[ \t]+"," ",txt).strip()
        if len(txt) > len(best):
            best = txt
    return best

def extract(pdf_path, out_jsonl, out_pages_dir, dpi=300):
    os.makedirs(out_pages_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    with open(out_jsonl, "w", encoding="utf-8") as w:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=dpi, alpha=False)
            img_path = os.path.join(out_pages_dir, f"p{i+1:03}.png")
            pix.save(img_path)

            img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is None: 
                # fallback
                img = cv2.imread(img_path)

            text = ocr_image(img)

            # 아주 단순 문제 블럭 분리(초기용): '확인|문제|예제' 기준
            blocks = re.split(r"(?:확인|문제|예제)\s*\d*", text)
            blocks = [b.strip() for b in blocks if b and len(b.strip())>15]

            for bi, blk in enumerate(blocks or [text]):
                rec = {
                    "id": f"{Path(pdf_path).name}_p{i+1}_{bi+1}",
                    "statement": blk,
                    "choices": [],
                    "answer": [],
                    "solution_steps": [],
                    "source_page_image": img_path
                }
                w.write(json.dumps(rec, ensure_ascii=False) + "\n")
    doc.close()

if __name__=="__main__":
    if len(sys.argv)<3:
        print("usage: python tools/ingest_pdf_ocr.py <pdf> <out.jsonl>")
        sys.exit(2)
    extract(sys.argv[1], sys.argv[2], "data/pages_ocr", dpi=300)

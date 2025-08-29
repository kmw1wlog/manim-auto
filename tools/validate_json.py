import sys, json, re

REQ_ROOT = ["title", "scenes"]

def bad(msg):
    print(f"[SCHEMA][ERROR] {msg}")
    sys.exit(1)

def warn(msg):
    print(f"[SCHEMA][WARN] {msg}")

def norm_range(r, default):
    if r is None or r is ... or not isinstance(r, (list, tuple)) or len(r) < 2:
        return default
    if len(r) == 2: return [r[0], r[1], 1]
    return list(r)

def check_tex(s):
    if "$" in s:
        # 매우 단순: $ 개수가 짝수인지
        if s.count("$") % 2 != 0:
            bad(f"Unbalanced $ in: {s[:50]}...")

def main():
    path = sys.argv[1]
    data = json.load(open(path, encoding="utf-8-sig"))

    for k in REQ_ROOT:
        if k not in data:
            bad(f"Missing root key: {k}")

    scenes = data.get("scenes", [])
    if not isinstance(scenes, list) or not scenes:
        bad("scenes must be non-empty list")

    for si, s in enumerate(scenes):
        shots = s.get("shots", [])
        if not isinstance(shots, list) or not shots:
            bad(f"scene[{si}].shots must be non-empty list")
        for ji, sh in enumerate(shots):
            mp = (sh.get("manim_preset") or "").upper().strip()
            if mp in ("PLOT",):
                p = sh.get("plot", {})
                if "expr" not in p or not isinstance(p["expr"], str):
                    bad(f"scene[{si}].shots[{ji}].plot.expr required")
                p["x_range"] = norm_range(p.get("x_range"), [0,10,1])
                p["y_range"] = norm_range(p.get("y_range"), [-1,1,0.5])
            if mp in ("DERIVATION",):
                steps = sh.get("steps", [])
                if not steps:
                    bad(f"scene[{si}].shots[{ji}].steps required")
                for st in steps:
                    if isinstance(st, dict):
                        t = st.get("tex") or ""
                    elif isinstance(st, str):
                        t = st
                    else:
                        t = ""
                    if t:
                        check_tex(t)

            # 텍스트류에 대충 $ 검사
            for key in ("content","description","title"):
                val = sh.get(key)
                if isinstance(val, str) and val:
                    check_tex(val)

    print("[SCHEMA] OK:", path)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python tools/validate_json.py <file.json>")
        sys.exit(2)
    main()

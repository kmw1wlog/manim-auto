import glob, os, json, traceback
from infer_one import convert

RAW_GLOB = "data/raw/*.txt"
OUT_DIR  = "out"
os.makedirs(OUT_DIR, exist_ok=True)

def main():
    files = sorted(glob.glob(RAW_GLOB))
    print(f"found {len(files)} files")
    fails = []
    for i, fp in enumerate(files, 1):
        stem = os.path.splitext(os.path.basename(fp))[0]
        try:
            with open(fp, encoding="utf-8") as f:
                script_text = f.read()
            data = convert(script_text, stem=stem)
            out_path = os.path.join(OUT_DIR, f"{stem}.json")
            with open(out_path, "w", encoding="utf-8") as w:
                json.dump(data, w, ensure_ascii=False, indent=2)
            print(f"[{i}/{len(files)}] ✅ {stem}.json")
        except SystemExit as e:
            print(f"[{i}/{len(files)}] ❌ {stem}: {e}")
            traceback.print_exc()
            fails.append((fp, str(e)))
        except Exception as e:
            print(f"[{i}/{len(files)}] ❌ {stem}: {e}")
            traceback.print_exc()
            fails.append((fp, str(e)))
    if fails:
        print("\n--- FAILS ---")
        for p, msg in fails:
            print("-", p, "->", msg)
        print("\nSee debug dumps under out/_debug/*.last.*")
    else:
        print("\nAll done 🎉")

if __name__ == "__main__":
    main()

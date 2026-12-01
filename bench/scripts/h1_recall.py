#!/usr/bin/env python3
"""H1: 기억 검색 훅 단독 채점. frozen/recall.py를 그대로 실행한다(수정 금지).
사용: python3 scripts/h1_recall.py data/questions.json results/h1.json
"""
import json, os, re, subprocess, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.environ.get("HOOK", os.path.join(ROOT, "frozen", "recall.py"))
MEM = os.path.expanduser(os.environ.get("RECALL_MEM_DIR", "~/.claude/projects/-Users-USER/memory"))

def n(s): return unicodedata.normalize("NFC", s or "").lower()

def run_hook(prompt):
    p = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps({"prompt": prompt}),
                       capture_output=True, text=True, timeout=300)  # 첫 실행은 임베딩 캐시를 만드느라 오래 걸림
    if not p.stdout.strip():
        return ""
    return json.loads(p.stdout)["hookSpecificOutput"]["additionalContext"]

def main(qpath, outpath):
    qs = json.load(open(qpath))
    index = n(open(os.path.join(MEM, "MEMORY.md")).read())
    rows = []
    for q in qs:
        ctx = run_hook(q["question"])
        files = re.findall(r"^### (\S+\.md)", ctx, re.M)
        answers = [q["answer"]] + q.get("alt_answers", []) if q["type"] == "memory" else []
        rows.append({
            "id": q["id"], "type": q["type"], "style": q["style"],
            "injected_chars": len(ctx), "files": files,
            "gold_hit": q.get("gold_file") in files if q["type"] == "memory" else None,
            "answer_in_ctx": any(n(a) in n(ctx) for a in answers) if answers else None,
            "answer_in_memory_index": any(n(a) in index for a in answers) if answers else None,
        })
    json.dump(rows, open(outpath, "w"), ensure_ascii=False, indent=1)
    mem = [r for r in rows if r["type"] == "memory"]; none = [r for r in rows if r["type"] == "none"]
    pct = lambda k, rs: f"{sum(bool(r[k]) for r in rs)}/{len(rs)}"
    print(f"memory {len(mem)} | answer_in_ctx {pct('answer_in_ctx', mem)} | gold_hit {pct('gold_hit', mem)} | "
          f"OLD baseline(answer in MEMORY.md) {pct('answer_in_memory_index', mem)}")
    for st in ("direct", "paraphrase", "vague"):
        rs = [r for r in mem if r["style"] == st]
        if rs:
            print(f"  {st:10s} n={len(rs):2d} answer {pct('answer_in_ctx', rs)} gold {pct('gold_hit', rs)} baseline {pct('answer_in_memory_index', rs)}")
    print(f"none {len(none)} | injected anything {sum(r['injected_chars'] > 0 for r in none)}/{len(none)}")
    inj = [r["injected_chars"] for r in mem if r["injected_chars"]]
    print(f"avg injected chars (memory, when injected) {sum(inj)/max(1,len(inj)):.0f}")

if __name__ == "__main__":
    main(*sys.argv[1:3])

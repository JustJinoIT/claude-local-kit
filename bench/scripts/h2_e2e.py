#!/usr/bin/env python3
"""H2: 실제 로컬 모드 OLD vs NEW. 문제마다 ABBA 순서로 번갈아 실행.
사용: python3 scripts/h2_e2e.py data/questions.json results/h2.json
"""
import json, os, random, subprocess, sys, time, hashlib, unicodedata, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda *p: os.path.join(ROOT, *p)
H = os.path.expanduser("~")
RAW = F("results", "raw_requests"); PTR = F("results", ".proxy_target")
ENV = dict(os.environ, CLAUDE_CODE_DISABLE_THINKING="1", CLAUDE_CODE_MAX_CONTEXT_TOKENS="65536",
           ANTHROPIC_SMALL_FAST_MODEL="qwen3.5:9b-64k", ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.5:9b-64k",
           ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.5:9b-64k", ANTHROPIC_DEFAULT_OPUS_MODEL="qwen3.5:9b-64k",
           CLAUDE_CODE_SUBAGENT_MODEL="qwen3.5:9b-64k", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
           ENABLE_TOOL_SEARCH="true", ANTHROPIC_BASE_URL="http://127.0.0.1:11500",
           ANTHROPIC_AUTH_TOKEN="ollama", ANTHROPIC_API_KEY="")

def cmd(cfg, prompt):
    return ["claude", "--setting-sources", "", "--settings", F("frozen", f"{cfg}-settings.json"),
            "--plugin-dir", f"{H}/.claude/local-llm-cmem", "--plugin-dir", f"{H}/.claude/local-llm-plugin",
            "--mcp-config", F("frozen", f"{cfg}-mcp.json"), "--strict-mcp-config", "--no-chrome",
            "--tools", "Bash", "Read", "Edit", "Write", "Glob", "Grep", "Skill", "ToolSearch",
            "--model", "qwen3.5:9b-64k", "--append-system-prompt-file", F("frozen", f"{cfg}-rules.md"),
            "-p", prompt, "--max-turns", os.environ.get("MAX_TURNS", "4"), "--output-format", "json"]

def n(s): return unicodedata.normalize("NFC", s or "").lower()

def run(cfg, q, tag):
    d = os.path.join(RAW, tag); open(PTR, "w").write(d)
    t = time.time()
    try:
        p = subprocess.run(cmd(cfg, q["question"]), env=ENV, cwd=H, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        p = subprocess.CompletedProcess([], 124, stdout='{"result": ""}', stderr="timeout")
    el = time.time() - t
    try: res = json.loads(p.stdout).get("result", "")
    except Exception: res = p.stdout[-2000:]
    reqs = sorted(glob.glob(os.path.join(d, "req_*.json")))
    tok = None
    if reqs:
        try: r = open(reqs[0] + ".resp", errors="ignore").read()
        except FileNotFoundError: r = ""
        import re; m = re.search(r'"input_tokens":\s*(\d+)', r); tok = int(m.group(1)) if m else None
    ans = [q["answer"]] + q.get("alt_answers", []) if q["type"] == "memory" else []
    return {"cfg": cfg, "seconds": round(el, 1), "requests": len(reqs), "first_input_tokens": tok,
            "answer": res, "auto_correct": any(n(a) in n(res) for a in ans) if ans else None}

def main(qpath, out):
    # 고정 해시 확인: 측정 대상이 사전등록 때와 같은지
    sums = dict(l.split()[::-1] for l in open(F("frozen", "SHA256SUMS")))
    NEW = os.environ.get("NEWCFG", "new2"); hook = {"new2": "recall2.py", "new4": "recall4.py", "new5": "recall5.py"}[NEW]
    for f in (f"frozen/{hook}", f"frozen/{NEW}-settings.json" if NEW != "new2" else None, f"frozen/{NEW}-rules.md" if NEW != "new2" else None):
        if f: assert hashlib.sha256(open(F(*f.split("/")), "rb").read()).hexdigest() == sums[f], f + " 변경됨"
    qs = json.load(open(qpath)); rng = random.Random(20261129)
    mem = rng.sample([q for q in qs if q["type"] == "memory"], 20)
    none = rng.sample([q for q in qs if q["type"] == "none"], 5)
    items = mem + none; rng.shuffle(items)
    proxy = subprocess.Popen([sys.executable, "-I", F("scripts", "proxy.py"), PTR]); time.sleep(1)
    rows = json.load(open(out)) if os.path.exists(out) else []
    done = {r["id"] for r in rows}
    try:
        for i, q in enumerate(items):
            if q["id"] in done: continue
            order = ["old", NEW] if i % 4 in (0, 3) else [NEW, "old"]   # ABBA
            free = subprocess.run(["sh", "-c", "vm_stat | awk '/free|inactive/{gsub(\"\\\\.\",\"\",$NF); s+=$NF} END{print s*16384/1048576}'"], capture_output=True, text=True).stdout.strip()
            power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.split("\n")[0].split("'")[1:2]
            row = {"id": q["id"], "power": power, "type": q["type"], "style": q["style"], "question": q["question"],
                   "gold": q.get("answer"), "order": order, "free_mb": free}
            for cfg in order:
                row[cfg] = run(cfg, q, f"{q['id']}_{cfg}_{os.environ.get('MAX_TURNS', '4')}")
            rows.append(row); json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
            print(q["id"], order, {c: (row[c]["seconds"], row[c]["first_input_tokens"], row[c]["auto_correct"]) for c in order}, flush=True)
    finally:
        proxy.terminate()

if __name__ == "__main__":
    main(*sys.argv[1:3])

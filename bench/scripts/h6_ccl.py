#!/usr/bin/env python3
"""H6: claude-code-local(1a5482a) 16GB 등급(MLX 서버 + Qwen3.5-4B bf16, 16K)에서 세 구성 비교.
C1 그쪽 실행 그대로(--bare), C2 그쪽 서버 + OLD 설정, C3 그쪽 서버 + NEW5 설정.
사용: python3 scripts/h6_ccl.py results/h6.json   (서버는 이 스크립트가 띄운다)
"""
import json, os, re, subprocess, sys, time, glob, threading, itertools, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda *p: os.path.join(ROOT, *p)
H = os.path.expanduser("~")
EXT = F("ext"); RAW = F("results", "raw_requests"); PTR = F("results", ".proxy_target")
TIER = {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": "8192", "CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS": "4000",
        "BASH_MAX_OUTPUT_LENGTH": "12000"}
BLOCK = os.environ.get("BLOCK", "4b")            # 4b: C1~C3, 9b: C4
C4_CTX = os.environ.get("C4_CTX", "16384")
SERVER_ENV = {"MLX_MODEL": os.path.join(EXT, "models", "Qwen3.5-4B-bf16" if BLOCK == "4b" else "Qwen3.5-9B-4bit"),
              "MLX_VISION": os.environ.get("C4_VISION", "1") if BLOCK == "9b" else "1",
              "MLX_MAX_CONTEXT": "16384" if BLOCK == "4b" else C4_CTX, "MLX_CACHE_LIMIT_GB": "1", "MLX_SUPPRESS_THINKING": "0",
              "MLX_MAX_IMAGE_SIDE": "1024"}
BASE = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_CODE_"))}
PROXY = "http://127.0.0.1:11500"
ENV_C1 = dict(BASE, **TIER, ANTHROPIC_BASE_URL=PROXY, ANTHROPIC_API_KEY="sk-local",
              CLAUDE_SESSION_LABEL="Small Mac · Local")
ENV_OURS = dict(BASE, **TIER, CLAUDE_CODE_DISABLE_THINKING="1", CLAUDE_CODE_MAX_CONTEXT_TOKENS="16384" if BLOCK == "4b" else C4_CTX,
                CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", ENABLE_TOOL_SEARCH="true",
                ANTHROPIC_BASE_URL=PROXY, ANTHROPIC_API_KEY="sk-local")
TURNS = os.environ.get("MAX_TURNS", "12")

def cmd(cfg, prompt):
    if cfg == "c1":   # launchers/Small Mac.command 그대로 (+ -p 헤드리스)
        return ["claude", "--model", "claude-sonnet-4-6", "--permission-mode", "auto", "--bare",
                "-p", prompt, "--max-turns", TURNS, "--output-format", "json"], ENV_C1
    old = {"c2": "old", "c3": "new5", "c4": "new5"}[cfg]
    return (["claude", "--setting-sources", "", "--settings", F("frozen", f"{old}-settings.json"),
             "--plugin-dir", f"{H}/.claude/local-llm-cmem", "--plugin-dir", f"{H}/.claude/local-llm-plugin",
             "--mcp-config", F("frozen", f"{old}-mcp.json"), "--strict-mcp-config", "--no-chrome",
             "--tools", "Bash", "Read", "Edit", "Write", "Glob", "Grep", "Skill", "ToolSearch",
             "--model", "claude-sonnet-4-6", "--append-system-prompt-file", F("frozen", f"{old}-rules.md"),
             "-p", prompt, "--max-turns", TURNS, "--output-format", "json"], ENV_OURS)

def run(cfg, q, tag):
    d = os.path.join(RAW, tag); open(PTR, "w").write(d)
    argv, env = cmd(cfg, q["question"]); t = time.time()
    try:
        p = subprocess.run(argv, env=env, cwd=H, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        p = subprocess.CompletedProcess([], 124, stdout='{"result": ""}', stderr="timeout")
    el = time.time() - t
    try: out = json.loads(p.stdout); res = out.get("result", ""); err = out.get("is_error")
    except Exception: res, err = p.stdout[-2000:], True
    reqs = sorted(glob.glob(os.path.join(d, "req_*.json")))
    tok, over = None, 0
    for i, rq in enumerate(reqs):
        try: r = open(rq + ".resp", errors="ignore").read()
        except FileNotFoundError: r = ""
        if i == 0:
            m = re.search(r'"input_tokens":\s*(\d+)', r); tok = int(m.group(1)) if m else None
        if "prompt is too long" in r or "MLX_MAX_CONTEXT" in r: over += 1
    return {"cfg": cfg, "seconds": round(el, 1), "requests": len(reqs), "first_input_tokens": tok,
            "context_overflows": over, "is_error": err, "rc": p.returncode, "answer": res,
            "stderr": (p.stderr or "")[-300:]}

PEAK = {"rss_mb": 0}
def watch(pid):
    while True:
        o = subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        if not o: return
        PEAK["rss_mb"] = max(PEAK["rss_mb"], int(o) // 1024); time.sleep(3)

def main(out):
    qs = {q["id"]: q for q in json.load(open(F("data", "questions_set4.json")))}
    ids = [r["id"] for r in json.load(open(F("results", "h2b.json")))] + [r["id"] for r in json.load(open(F("results", "h2c.json")))]
    if os.environ.get("LIMIT"): ids = ids[:int(os.environ["LIMIT"])]
    perms = list(itertools.permutations(["c1", "c2", "c3"])) if BLOCK == "4b" else [("c4",)]
    subprocess.run(["ollama", "stop", "qwen3.5:9b-64k"], capture_output=True)
    log = open(F("results", "h6_server.log"), "w")
    srv = subprocess.Popen([os.path.join(EXT, "mlxenv", "bin", "python3"), os.path.join(EXT, "claude-code-local", "proxy", "server.py")],
                           env=dict(os.environ, **SERVER_ENV), stdout=log, stderr=subprocess.STDOUT)
    threading.Thread(target=watch, args=(srv.pid,), daemon=True).start()
    for _ in range(180):
        try:
            if b"ok" in urllib.request.urlopen("http://127.0.0.1:4000/health", timeout=2).read(): break
        except Exception: time.sleep(2)
    else: srv.terminate(); sys.exit("server did not start")
    proxy = subprocess.Popen([sys.executable, "-I", F("scripts", "proxy.py"), PTR], env=dict(os.environ, PROXY_UP="http://127.0.0.1:4000"))
    time.sleep(1)
    rows = json.load(open(out)) if os.path.exists(out) else []
    done = {r["id"] for r in rows}
    try:
        for i, qid in enumerate(ids):
            if qid in done: continue
            q = qs[qid]; order = list(perms[i % len(perms)])
            power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.split("\n")[0].split("'")[1:2]
            row = {"id": qid, "power": power, "type": q["type"], "question": q["question"], "gold": q.get("answer"), "order": order}
            for cfg in order:
                row[cfg] = run(cfg, q, f"h6_{qid}_{cfg}")
            row["server_peak_rss_mb"] = PEAK["rss_mb"]
            try: row["health"] = json.loads(urllib.request.urlopen("http://127.0.0.1:4000/health", timeout=5).read())
            except Exception as e: row["health"] = {"error": str(e)}
            rows.append(row); json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
            print(qid, order, {c: (row[c]["seconds"], row[c]["first_input_tokens"], row[c]["context_overflows"]) for c in order}, row["health"].get("mx_peak_gb"), flush=True)
    finally:
        proxy.terminate(); srv.terminate()

if __name__ == "__main__":
    main(sys.argv[1])

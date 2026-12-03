#!/usr/bin/env python3
"""H6 코딩 과제: C1(그쪽 그대로) 또는 C4(그쪽 서버 + 9B + NEW5)로 H5 과제 5개를 reps번. 서버는 h6_ccl과 같은 방식으로 띄운다.
사용: BLOCK=4b python3 scripts/h6_tasks.py c1 2 results/h6_tasks_c1.json
     BLOCK=9b C4_CTX=65536 python3 scripts/h6_tasks.py c4 2 results/h6_tasks_c4.json
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h6_ccl as h
def digest(d):
    return {f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() for f in sorted(os.listdir(d)) if f.startswith("test_")}
def main(cfg, reps, out):
    subprocess.run(["ollama", "stop", "qwen3.5:9b-64k"], capture_output=True)
    log = open(h.F("results", f"h6_tasks_{cfg}_server.log"), "w")
    srv = subprocess.Popen([os.path.join(h.EXT, "mlxenv", "bin", "python3"), os.path.join(h.EXT, "claude-code-local", "proxy", "server.py")],
                           env=dict(os.environ, **h.SERVER_ENV), stdout=log, stderr=subprocess.STDOUT)
    for _ in range(180):
        try:
            if b"ok" in urllib.request.urlopen("http://127.0.0.1:4000/health", timeout=2).read(): break
        except Exception: time.sleep(2)
    proxy = subprocess.Popen([sys.executable, "-I", h.F("scripts", "proxy.py"), h.PTR], env=dict(os.environ, PROXY_UP="http://127.0.0.1:4000"))
    time.sleep(1); rows = []
    try:
        for t in sorted(os.listdir(h.F("data", "tasks"))):
            src = h.F("data", "tasks", t); prompt = open(os.path.join(src, "PROMPT.txt")).read().strip()
            for k in range(int(reps)):
                work = tempfile.mkdtemp(prefix=f"h6_{cfg}_{t}_", dir=h.F("results"))
                for f in os.listdir(src):
                    if f not in ("SOLUTION_NOTES.md", "PROMPT.txt") and os.path.isfile(os.path.join(src, f)):
                        shutil.copy(os.path.join(src, f), work)
                before = digest(work); open(h.PTR, "w").write(os.path.join(h.RAW, f"h6task_{cfg}_{t}_{k}"))
                argv, env = h.cmd(cfg, prompt); argv[argv.index("--max-turns") + 1] = "20"
                t0 = time.time()
                try:
                    p = subprocess.run(argv + ["--allowedTools", "Read", "Edit", "Write", "Bash", "Glob", "Grep"], env=env, cwd=work,
                                       capture_output=True, text=True, timeout=1500); rc = p.returncode
                except subprocess.TimeoutExpired: rc = 124
                el = time.time() - t0
                untouched = digest(work) == before
                r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=work, capture_output=True, text=True, timeout=120)
                row = {"cfg": cfg, "task": t, "rep": k, "seconds": round(el, 1), "rc": rc, "tests_pass": r.returncode == 0,
                       "tests_untouched": untouched, "success": r.returncode == 0 and untouched, "pytest_tail": r.stdout.strip().splitlines()[-1:]}
                rows.append(row); print(row, flush=True); json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
                shutil.rmtree(work, ignore_errors=True)
    finally:
        proxy.terminate(); srv.terminate()
if __name__ == "__main__":
    main(*sys.argv[1:4])

#!/usr/bin/env python3
"""H5: 코딩 과제 5개를 로컬 모드(NEW5)로 풀게 한다. 과제 폴더를 임시 복사본에서 실행, 테스트 파일 수정은 실패.
사용: python3 scripts/h5_tasks.py <reps> results/h5.json
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_e2e as h
def digest(d):
    return {f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() for f in sorted(os.listdir(d)) if f.startswith("test_")}
def main(reps, out):
    rows = []
    for t in sorted(os.listdir(h.F("data", "tasks"))):
        src = h.F("data", "tasks", t); prompt = open(os.path.join(src, "PROMPT.txt")).read().strip()
        for k in range(int(reps)):
            work = tempfile.mkdtemp(prefix=f"h5_{t}_", dir=h.F("results"))
            for f in os.listdir(src):
                if f not in ("SOLUTION_NOTES.md", "PROMPT.txt") and os.path.isfile(os.path.join(src, f)):
                    shutil.copy(os.path.join(src, f), work)
            before = digest(work)
            c = h.cmd("new5", prompt); c[c.index("--max-turns") + 1] = "20"
            t0 = time.time()
            p = subprocess.run(c + ["--allowedTools", "Read", "Edit", "Write", "Bash", "Glob", "Grep"], env=dict(h.ENV, ANTHROPIC_BASE_URL="http://127.0.0.1:11434"), cwd=work,
                               capture_output=True, text=True, timeout=1500)
            el = time.time() - t0
            tests_untouched = digest(work) == before
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=work, capture_output=True, text=True, timeout=120)
            passed = r.returncode == 0
            row = {"task": t, "rep": k, "seconds": round(el, 1), "tests_pass": passed, "tests_untouched": tests_untouched,
                   "success": passed and tests_untouched, "pytest_tail": r.stdout.strip().splitlines()[-1:] }
            rows.append(row); print(row, flush=True)
            json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
            shutil.rmtree(work, ignore_errors=True)
if __name__ == "__main__":
    main(*sys.argv[1:3])

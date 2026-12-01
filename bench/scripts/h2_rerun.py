#!/usr/bin/env python3
"""H2 재실행: 빈 답이 나온 문제만, 원래 순서 그대로, MAX_TURNS 환경변수 값으로."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_e2e as h
orig = json.load(open(h.F("results", "h2.json"))); qs = {q["id"]: q for q in json.load(open(h.F("data", "questions_set2.json")))}
ids = [r["id"] for r in orig if any(r[c]["answer"].strip() == "" for c in r["order"])]
out = h.F("results", "h2_rerun12.json"); rows = json.load(open(out)) if os.path.exists(out) else []
done = {r["id"] for r in rows}; print("rerun ids", ids, flush=True)
proxy = subprocess.Popen([sys.executable, "-I", h.F("scripts", "proxy.py"), h.PTR]); time.sleep(1)
try:
    for r in orig:
        if r["id"] not in ids or r["id"] in done: continue
        row = {k: r[k] for k in ("id", "type", "style", "question", "gold", "order")}
        for c in r["order"]:
            row[c] = h.run(c, qs[r["id"]], f"{r['id']}_{c}_t12")
        rows.append(row); json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
        print(r["id"], {c: (row[c]["seconds"], row[c]["requests"], len(row[c]["answer"])) for c in r["order"]}, flush=True)
finally:
    proxy.terminate()

#!/usr/bin/env python3
"""H2b 재실행: 덮개 닫힘(잠자기) 뒤에 돈 3문제만, 원래 순서 그대로, 턴 제한 12."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_e2e as h
IDS = ["u37", "u42", "u02"]
orig = json.load(open(h.F("results", "h2b.json"))); qs = {q["id"]: q for q in json.load(open(h.F("data", "questions_set4.json")))}
out = h.F("results", "h2b_rerun.json"); rows = json.load(open(out)) if os.path.exists(out) else []
done = {r["id"] for r in rows}
proxy = subprocess.Popen([sys.executable, "-I", h.F("scripts", "proxy.py"), h.PTR]); time.sleep(1)
try:
    for r in orig:
        if r["id"] not in IDS or r["id"] in done: continue
        row = {k: r[k] for k in ("id", "type", "style", "question", "gold", "order")}
        row["power"] = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.splitlines()[:1]
        for c in r["order"]:
            row[c] = h.run(c, qs[r["id"]], f"{r['id']}_{c}_rerun")
        rows.append(row); json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
        print(r["id"], {c: (row[c]["seconds"], len(row[c]["answer"])) for c in r["order"]}, flush=True)
finally:
    proxy.terminate()

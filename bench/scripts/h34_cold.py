#!/usr/bin/env python3
"""H3/H4: 캡처한 실제 Claude Code 첫 요청을 /v1/messages로 다시 보내 처음 읽기·이어 읽기 시간을 잰다.
사용: python3 scripts/h34_cold.py <model> <captured_req.json> <reps> <out.json>
매 회: 모델 내림 → 작은 요청으로 로드(로드 시간 기록) → 실제 요청(처음 읽기) → 사용자 턴 하나 더 붙여 재요청(이어 읽기)
"""
import json, sys, time, urllib.request, subprocess
U = "http://127.0.0.1:11434"
def post(path, body, timeout=900):
    t = time.time()
    r = urllib.request.urlopen(urllib.request.Request(U + path, json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-api-key": "ollama", "anthropic-version": "2023-06-01"}), timeout=timeout)
    d = json.loads(r.read()); return time.time() - t, d
def main(model, reqf, reps, out):
    base = json.load(open(reqf)); base.update(model=model, stream=False, max_tokens=64)
    base.pop("thinking", None)
    rows = []
    for k in range(int(reps)):
        subprocess.run(["ollama", "stop", model], capture_output=True); time.sleep(3)
        for m in ("qwen3.5:9b-64k", "qwen3.5:9b-mlx-64k"):
            subprocess.run(["ollama", "stop", m], capture_output=True)
        time.sleep(2)
        tl, _ = post("/api/generate", {"model": model, "prompt": "", "keep_alive": "10m"})
        t1, d1 = post("/v1/messages", base)
        follow = dict(base, messages=base["messages"] + [
            {"role": "assistant", "content": d1.get("content") or [{"type": "text", "text": "ok"}]},
            {"role": "user", "content": "고마워. 한 줄로 요약해줘."}])
        t2, d2 = post("/v1/messages", follow)
        ps = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout.splitlines()[1:2]
        power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.split("\n")[0].split("'")[1:2]
        row = {"rep": k, "power": power, "load_s": round(tl, 2), "first_s": round(t1, 2), "second_s": round(t2, 2),
               "input_tokens": d1.get("usage", {}).get("input_tokens"), "output_tokens_2": d2.get("usage", {}).get("output_tokens"),
               "ollama_ps": ps[0] if ps else ""}
        rows.append(row); print(row, flush=True)
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    main(*sys.argv[1:5])

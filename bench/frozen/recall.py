#!/usr/bin/env python3
"""UserPromptSubmit 훅(로컬 LLM 전용): 질문과 관련된 기억 파일만 골라 발췌해 붙인다.

MEMORY.md 전체(약 3천 토큰)를 매번 시스템 프롬프트에 넣는 대신, 질문마다 관련 기억 2~3개(약 800토큰 이하)만
그 턴의 사용자 메시지 뒤에 붙인다. 앞부분이 바뀌지 않으므로 Ollama 프롬프트 캐시가 유지된다.
외부 통신 없음. 실패하면 조용히 아무것도 안 붙인다.
"""
import json, os, re, sys, unicodedata

MEM_DIR = os.path.expanduser("~/.claude/projects/-Users-USER/memory")
BUDGET = 2400          # 붙일 최대 글자 수 (한글 기준 약 800토큰)
PER_FILE = 900         # 파일당 본문 발췌 길이
TOP = 3
MIN_SCORE = 6.0   # idf 합(주제어 일치는 3배)

STOP = set("그거 이거 저거 그리고 근데 그래서 뭐야 뭐지 뭐였지 어디 언제 어떻게 왜 있어 했어 해줘 알려줘 좀 다시 지금 오늘 내가 너가 우리 그냥 이제 혹시 진짜 하면 되는 안되는 하는 되나 있나 그때 이번 저번 무슨 어떤 정도 까지 어디까지 몇 찾아 만들 고쳐 봐줘 알아봐 확인 설명 써줘 짜줘".split())
ALIAS = {"깃허브": "github", "깃헙": "github", "인스타": "instagram", "인스타그램": "instagram", "스레드": "threads",
         "쓰레드": "threads", "로컬": "local", "릴스": "reels", "텔레그램": "telegram", "크론": "cron", "도커": "docker",
         "옵시디언": "obsidian", "클로드": "claude", "제미나이": "gemini"}
# 끝에 붙는 조사·어미(긴 것부터). 떼고 남은 말을 단어로 쓴다.
ENDINGS = sorted("은 는 이 가 을 를 에 의 도 만 와 과 로 으로 에서 에게 한테 까지 부터 보다 처럼 이랑 랑 이나 나 이야 야 이었지 였지 이었어 였어 했지 했어 해뒀지 해둬 해줘 줘 써 써도 돼 됐어 됐지 할 때 하는 하던 했던 인데 인가 이지 지 요 어 아".split(), key=len, reverse=True)

def norm(s): return unicodedata.normalize("NFC", s).lower()

def terms(text):
    out = set()
    for w in re.findall(r"[0-9a-z가-힣][0-9a-z가-힣._/+-]*", norm(text)):
        w = w.strip("-_.")
        if re.match(r"[가-힣]", w):
            for e in ENDINGS:
                if w.endswith(e) and len(w) - len(e) >= 2:
                    w = w[: -len(e)]; break
        if len(w) >= 2 and w not in STOP:
            out.add(w); out.add(ALIAS.get(w, w))
    return out

def parse(path):
    raw = open(path, encoding="utf-8", errors="ignore").read()
    name = desc = ""; body = raw
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if m:
        fm, body = m.group(1), m.group(2)
        n = re.search(r"^name:\s*(.+)$", fm, re.M); d = re.search(r"^description:\s*(.+)$", fm, re.M)
        name = n.group(1).strip().strip('"') if n else ""
        desc = d.group(1).strip().strip('"') if d else ""
    return name, desc, body.strip()

def main():
    try:
        prompt = json.load(sys.stdin).get("prompt", "")
    except Exception:
        return
    q = terms(prompt)
    if not q:
        return
    docs = []
    for fn in os.listdir(MEM_DIR):
        if not fn.endswith(".md") or fn == "MEMORY.md":
            continue
        try:
            name, desc, body = parse(os.path.join(MEM_DIR, fn))
        except Exception:
            continue
        head = norm(fn.replace("_", " ") + " " + name + " " + desc)
        docs.append((fn, desc, body, head, head + " " + norm(body)))
    import math
    N = len(docs)
    df = {t: sum(t in d[4] for d in docs) for t in q}
    q = {t for t in q if 0 < df[t] <= N // 2}          # 아무 데도 없거나 절반 넘게 나오는 말은 변별력 없음
    if not q or not docs:
        return
    idf = {t: math.log((N + 1) / (1 + df[t])) for t in q}
    scored = []
    for fn, desc, body, head, full in docs:
        h = {t for t in q if t in head}
        if not h:                                           # 주제어(파일명·설명)에 최소 하나는 맞아야 함
            continue
        s = sum(idf[t] * (3 if t in h else 1) for t in q if t in full)
        if s >= MIN_SCORE:
            scored.append((s, fn, desc, body))
    if not scored:
        return
    scored.sort(reverse=True)
    best = scored[0][0]
    scored = [x for x in scored[:TOP] if x[0] >= 0.6 * best]
    out, used = [], 0
    for s, fn, desc, body in scored:
        lines = [l for l in body.splitlines() if l.strip()]
        # 탐욕 선택: 아직 안 맞힌 (드문) 단어를 새로 맞히는 줄부터. 긴 줄은 맞은 단어 주변만 잘라 넣는다.
        lt = [{t for t in q if t in norm(l)} for l in lines]
        keep, size, covered = set(), 0, set()
        while True:
            cand = [(sum(idf[t] for t in lt[i] - covered), sum(idf[t] for t in lt[i]), i)
                    for i in range(len(lines)) if i not in keep and lt[i]]
            cand = [c for c in cand if c[0] > 0] or [c for c in cand if size < PER_FILE // 2]
            if not cand:
                break
            _, _, i = max(cand)
            seg = lines[i]
            if len(seg) > 400:
                t0 = max(lt[i] - covered or lt[i], key=lambda t: idf[t])
                pos = norm(seg).find(t0)
                seg = seg[max(0, pos - 150): pos + 250]
            if size + len(seg) > PER_FILE:
                break
            keep.add(i); size += len(seg); covered |= lt[i]; lines[i] = seg
        excerpt = "\n".join(lines[i] for i in sorted(keep)) or body[:PER_FILE]
        block = f"### {fn}\n{desc}\n{excerpt}"[: max(0, BUDGET - used)]
        if not block:
            break
        out.append(block); used += len(block)
    msg = ("[기억 검색] 질문과 관련된 저장된 기억(사실 확인용, 오래된 내용일 수 있음). "
           f"더 필요하면 Read로 {MEM_DIR}/<파일명> 전체를 읽을 것.\n\n" + "\n\n".join(out))
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}}, ensure_ascii=False))

if __name__ == "__main__":
    main()

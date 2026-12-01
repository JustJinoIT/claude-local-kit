import json, os, subprocess, sys, time

CL = os.path.join(os.path.dirname(__file__), "..", "bin", "cl")


def write(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def user(text, **kw):
    return {"type": "user", "message": {"role": "user", "content": text}, **kw}


def asst(model, text, tools=()):
    content = [{"type": "text", "text": text}] + [
        {"type": "tool_use", "name": n, "input": {"file_path": p}} for n, p in tools]
    return {"type": "assistant", "message": {"role": "assistant", "model": model, "content": content}}


def run(tmp_path, *args):
    home = tmp_path / "home"; work = tmp_path / "work"; work.mkdir(exist_ok=True)
    env = dict(os.environ, HOME=str(home), CLAUDE_LOCAL_BIN="echo")
    return subprocess.run([sys.executable, "-I", CL, *args], cwd=work, env=env, capture_output=True, text=True), home, work


def proj(home, work):
    import re
    return home / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(work))


def test_builds_memo_from_claude_session_and_skips_noise(tmp_path):
    p, home, work = run(tmp_path, "--dry-run")
    assert p.returncode == 1                                    # 기록 없음
    d = proj(home, work)
    write(str(d / "a.jsonl"), [
        user("결제 모듈 리팩터링 시작하자", origin={"kind": "human"}),
        user("<system-reminder>무시</system-reminder>"),
        user("Another Claude session sent a message", isMeta=True, origin={"kind": "peer"}),
        user("Summary:\n앞에서 결제 모듈을 둘로 나눴다", isCompactSummary=True),
        asst("claude-opus-5-5", "pay.py 를 나눴고 다음은 테스트 추가", tools=[("Edit", "/w/pay.py")]),
        user("테스트도 해줘", origin={"kind": "human"}),
    ])
    time.sleep(0.01)
    write(str(d / "b.jsonl"), [user("로컬에서 한 질문"), asst("qwen3.5:9b-64k", "로컬 답")])   # 더 최신이지만 로컬 기록
    p, _, _ = run(tmp_path, "--dry-run")
    assert p.returncode == 0, p.stderr
    memo = open(p.stdout.strip()).read()
    assert "결제 모듈 리팩터링 시작하자" in memo and "테스트도 해줘" in memo
    assert "앞에서 결제 모듈을 둘로 나눴다" in memo
    assert "/w/pay.py" in memo and "다음은 테스트 추가" in memo
    assert "system-reminder" not in memo and "Another Claude session" not in memo and "로컬 답" not in memo
    assert len(memo) <= 6001


def test_launches_local_with_memo_and_passthrough_args(tmp_path):
    _, home, work = run(tmp_path, "--dry-run")
    write(str(proj(home, work) / "a.jsonl"), [user("시작", origin={"kind": "human"}), asst("claude-sonnet-5-5", "끝")])
    p, _, _ = run(tmp_path, "-p")
    assert p.returncode == 0, p.stderr
    out = p.stdout.strip()
    assert out.startswith("-p ") and "인계 메모" in out and "## 처음 요청\n시작" in out

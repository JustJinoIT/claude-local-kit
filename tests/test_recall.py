import json, os, subprocess, sys, tempfile
HOOK = os.path.join(os.path.dirname(__file__), "..", "hooks", "recall.py")

MEMS = {
    "project_contest.md": "---\nname: contest\ndescription: 오픈소스 공모전 제출 기록\n---\n제출 완료 2026-08-27. 접수번호 663, 팀명 봉화.\n발표는 9월 초.\n",
    "project_tax.md": "---\nname: tax\ndescription: 세금 절감 해커톤\n---\n55건 제출, 모두 accepted.\n박스 단위 가격을 m당으로 환산함.\n",
    "feedback_style.md": "---\nname: style\ndescription: 글쓰기 규칙\n---\n약점 목록을 나열하지 말 것.\n",
}

def run(prompt, env_extra=None, mem=None, inp_extra=None):
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "proj"); memd = os.path.join(proj, "memory"); os.makedirs(memd)
        for fn, body in (mem or MEMS).items():
            open(os.path.join(memd, fn), "w").write(body)
        inp = {"prompt": prompt, "transcript_path": os.path.join(proj, "abc.jsonl"), "cwd": "/nowhere"}
        inp.update(inp_extra or {})
        env = dict(os.environ, RECALL_NO_EMBED="1", RECALL_CACHE_DIR=os.path.join(root, "cache"))
        env.pop("RECALL_MEM_DIR", None); env.update(env_extra or {})
        p = subprocess.run([sys.executable, HOOK], input=json.dumps(inp), capture_output=True, text=True, env=env, timeout=60)
        assert p.returncode == 0, p.stderr
        return json.loads(p.stdout)["hookSpecificOutput"]["additionalContext"] if p.stdout.strip() else ""

def test_finds_fact_by_keyword_with_josa():
    ctx = run("봉화 접수번호가 몇 번이었지?")
    assert "663" in ctx and "project_contest.md" in ctx

def test_other_fact():
    assert "55건" in run("세금 해커톤에서 몇 건 제출했어?")

def test_prompt_without_any_matching_word_injects_nothing():
    assert run("qwzx plmk") == ""

def test_missing_memory_dir_is_silent():
    assert run("봉화 접수번호", inp_extra={"transcript_path": "/no/such/x.jsonl"}) == ""

def test_env_override_dir():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.md"), "w").write("---\ndescription: 기차 예매\n---\n예매 봇 이름은 헌터.\n")
        assert "헌터" in run("기차 예매 봇 이름 뭐였지", env_extra={"RECALL_MEM_DIR": d})

def test_budget_respected():
    big = {f"m{i}.md": "---\ndescription: 봉화 기록\n---\n" + ("봉화 접수번호 663 관련 긴 줄 " * 30 + "\n") * 20 for i in range(10)}
    assert len(run("봉화 접수번호 뭐였지", mem=big)) < 2400 + 300

def test_bad_stdin_is_silent():
    p = subprocess.run([sys.executable, HOOK], input="not json", capture_output=True, text=True)
    assert p.returncode == 0 and p.stdout == ""

def test_short_backchannel_injects_nothing():
    assert run("어 그치 너가 좀 해라") == ""

def test_block_shows_date():
    import re
    assert re.search(r"### project_contest\.md \(\d{4}-\d{2}-\d{2} 기록\)", run("봉화 접수번호가 몇 번이었지?"))

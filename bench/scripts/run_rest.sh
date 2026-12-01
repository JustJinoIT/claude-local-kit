#!/bin/zsh
# H4가 끝난 뒤 남은 측정을 순서대로(Ollama를 동시에 쓰지 않게)
cd ~/dev/_active/local-llm-bench
while pgrep -f h34_cold.py >/dev/null; do sleep 15; done
export RECALL_MEM_DIR=~/.claude/projects/-Users-USER/memory RECALL_CACHE=$PWD/results/recall2_cache_dev.json
echo "== H1 set4"; for v in recall recall2 recall5; do echo "-- $v"; HOOK=$PWD/frozen/$v.py python3 scripts/h1_recall.py data/questions_set4.json results/h1_set4_$v.json; done
echo "-- recall5 RECALL_NO_EMBED"; RECALL_NO_EMBED=1 HOOK=$PWD/frozen/recall5.py python3 scripts/h1_recall.py data/questions_set4.json results/h1_set4_recall5_noembed.json
echo "== H3b interleaved"; O=$(ls results/raw_requests/t45_old/req_*.json | head -1); N=$(ls results/raw_requests/t45_new2/req_*.json | head -1)
for k in 1 2 3 4 5 6; do if (( k % 2 )); then a=old; b=new2; else a=new2; b=old; fi
  for c in $a $b; do f=$O; [ $c = new2 ] && f=$N; python3 scripts/h34_cold.py qwen3.5:9b-64k $f 1 results/h3b_${c}_$k.json | cut -c1-120; done; done
echo "== H2b set4 new5 vs old"; NEWCFG=new5 MAX_TURNS=12 python3 scripts/h2_e2e.py data/questions_set4.json results/h2b.json
echo "== H5"; python3 scripts/h5_tasks.py 2 results/h5.json
echo ALL-DONE

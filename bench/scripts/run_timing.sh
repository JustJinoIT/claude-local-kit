#!/bin/zsh
cd ~/dev/_active/local-llm-bench
echo "start $(date)"; pmset -g batt | head -1
echo skip-H3b


echo "== H2b set4 new5 vs old"; NEWCFG=new5 MAX_TURNS=12 python3 scripts/h2_e2e.py data/questions_set4.json results/h2b.json 2>&1 | grep -v -E 'BrokenPipe|^---|Exception occurred|Traceback|^  '
echo "end $(date)"; pmset -g log | grep -E ' (Sleep|Wake) ' | awk -v s="$(date -v-4H '+%Y-%m-%d %H:%M')" '$1" "$2 >= s' | tail -5
echo ALL-DONE

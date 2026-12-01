#!/bin/sh
# 공개 예시 기억(sample/)으로 기억 검색 정확도(H1)를 재현한다. 필요: Ollama + bge-m3, python3.
# 결과: sample_results/h1_<버전>.json, 화면에 요약.
set -eu
B="$(cd "$(dirname "$0")" && pwd)"; OUT="$B/sample_results"; mkdir -p "$OUT"
MEM="$B/sample/memory"; Q="$B/sample/questions.json"
# v1(frozen/recall.py)은 기억 폴더 경로가 코드에 고정돼 있어, 임시 HOME 아래 그 경로로 예시 기억을 연결해 그대로 돌린다(코드 수정 없음).
FAKE="$OUT/home"; mkdir -p "$FAKE/.claude/projects"; ln -sfn "$MEM" "$FAKE/.claude/projects/-Users-USER/memory" 2>/dev/null || true
[ -e "$FAKE/.claude/projects/-Users-USER/memory" ] || { mkdir -p "$FAKE/.claude/projects/-Users-USER"; ln -sfn "$MEM" "$FAKE/.claude/projects/-Users-USER/memory"; }
echo "-- v1 (키워드)"; HOME="$FAKE" RECALL_MEM_DIR="$MEM" HOOK="$B/frozen/recall.py" python3 "$B/scripts/h1_recall.py" "$Q" "$OUT/h1_v1.json"
for v in recall2 recall5; do
  echo "-- $v"; RECALL_MEM_DIR="$MEM" RECALL_CACHE="$OUT/cache_$v.json" HOOK="$B/frozen/$v.py" python3 "$B/scripts/h1_recall.py" "$Q" "$OUT/h1_$v.json"
done
echo "-- kit hook (hooks/recall.py)"; RECALL_MEM_DIR="$MEM" RECALL_CACHE="$OUT/cache_kit.json" python3 "$B/../hooks/recall.py" --warm
RECALL_MEM_DIR="$MEM" RECALL_CACHE="$OUT/cache_kit.json" HOOK="$B/../hooks/recall.py" python3 "$B/scripts/h1_recall.py" "$Q" "$OUT/h1_kit.json"

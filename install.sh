#!/bin/sh
# claude-local-kit 설치. 평소 Claude Code 설정(~/.claude/settings.json 등)은 건드리지 않는다.
#   ~/.claude-local-kit/   훅·설정·규칙
#   ~/.local/bin/claude-local   실행 명령
#   ~/.local/bin/cl             Claude 세션이 끊긴 폴더에서 인계 메모와 함께 로컬 모드로 이어 가기
#   Ollama 모델: <기본 모델>-64k(컨텍스트 64k), bge-m3(기억 검색용 임베딩)
set -eu
SRC="$(cd "$(dirname "$0")" && pwd)"; KIT="$HOME/.claude-local-kit"
BASE="${1:-qwen3.5:9b}"; MODEL="${BASE}-64k"
command -v ollama >/dev/null || { echo "Ollama가 필요합니다: https://ollama.com"; exit 1; }
command -v claude >/dev/null || { echo "Claude Code가 필요합니다"; exit 1; }
command -v python3 >/dev/null || { echo "python3가 필요합니다"; exit 1; }
mkdir -p "$KIT" "$HOME/.local/bin"
for f in settings.json mcp.json rules.md; do
  if [ -f "$KIT/$f" ] && [ "$f" = rules.md ]; then continue; fi        # 사용자가 고친 규칙은 그대로 둠
  [ -f "$KIT/$f" ] && cp "$KIT/$f" "$KIT/$f.bak.$(date +%Y%m%d%H%M%S)"
  cp "$SRC/config/$f" "$KIT/$f"
done
cp "$SRC/hooks/recall.py" "$KIT/recall.py"
echo "$MODEL" > "$KIT/model"
ollama pull "$BASE"
printf 'FROM %s\nPARAMETER num_ctx 65536\n' "$BASE" > "$KIT/Modelfile"
ollama create "$MODEL" -f "$KIT/Modelfile"
ollama pull bge-m3 || echo "bge-m3를 받지 못했습니다. 기억 검색은 단어 검색만으로 동작합니다."
for b in claude-local cl; do cp "$SRC/bin/$b" "$HOME/.local/bin/$b"; chmod +x "$HOME/.local/bin/$b"; done
echo
echo "설치 완료. 실행: claude-local   이어 가기: cl   (~/.local/bin 이 PATH에 있어야 합니다)"
echo "권장: Ollama가 5분 동안 안 쓰면 모델을 내려 다시 읽느라 멈추지 않게 유지 시간을 늘리세요."
echo "  launchctl setenv OLLAMA_KEEP_ALIVE 4h   그다음 Ollama 앱을 다시 시작"

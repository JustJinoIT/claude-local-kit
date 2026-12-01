#!/bin/sh
# 설치한 것을 휴지통(~/.Trash)으로 옮긴다. 지우지 않으므로 되돌릴 수 있다.
# Ollama 모델은 그대로 둔다(지우려면: ollama rm <모델>).
set -eu
TS=$(date +%Y%m%d%H%M%S); T="$HOME/.Trash/claude-local-kit-$TS"; mkdir -p "$T"
for p in "$HOME/.claude-local-kit" "$HOME/.local/bin/claude-local" "$HOME/.local/bin/cl" "$HOME/.cache/claude-local-kit"; do
  [ -e "$p" ] && mv "$p" "$T/"
done
echo "휴지통으로 옮김: $T"

---
name: tidy-cli
description: tidy 파일 정리 CLI 사양, 버그, 성능
metadata:
  type: project
---
# tidy (파일 정리 CLI)
- Go 1.23.2, cobra 사용, 저장소 ~/dev/tidy
- 명령: tidy scan --depth 3 / tidy move --dry-run / tidy undo
- 설정 파일 ~/.config/tidy/config.toml
- 기본 무시 목록: .git, node_modules, .DS_Store
- 규칙 매칭은 glob, 정규식은 re: 접두사
- 2026-08-30 버그: 심볼릭 링크 순환에서 무한 루프. 방문한 inode 집합(visited) 누락이 원인. 깊이 제한과 별개로 고침
- undo 로그는 ~/.local/state/tidy/undo.jsonl, 최대 500줄
- v0.4.1 (2026-09-14)
- 2026-11-10 v0.5.0 릴리즈: --dry-run 기본값을 true 로 변경 (breaking)
- 성능: 파일 10만개 스캔 1.8초 (M2 기준)
- 서버나 크론 없음, 로컬 전용
- 릴리즈 절차는 cli-release-rules 참고

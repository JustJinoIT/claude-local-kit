---
name: commit-rules
description: 커밋·푸시 규칙과 시크릿 스캔
metadata:
  type: feedback
---
# 커밋 규칙
- 메시지: type(scope): 한국어 요약, 72자 이내
- type 은 feat fix chore docs refactor 만 사용
- 혼자 쓰는 저장소는 PR 없이 main 직접 푸시. 단 물길은 dev→main
- push 전 시크릿 스캔: git diff --cached | grep -E "AKIA|sk-|BEGIN PRIVATE"
- .env 는 .gitignore 필수
- force push 는 사용자가 직접 실행
- 한 커밋에 한 가지만. 포맷팅 변경은 별도 커밋 (2026-09-25 결정)
- pre-commit 훅: ruff format + ruff check (Go 는 gofmt)
- 태그 푸시는 별도로 확인받기

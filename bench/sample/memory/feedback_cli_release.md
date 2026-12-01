---
name: cli-release-rules
description: CLI 릴리즈 절차와 주의사항
metadata:
  type: feedback
---
# CLI 릴리즈 규칙
- 절차: make lint test → 태그 vX.Y.Z → goreleaser release --clean
- 릴리즈 노트는 영어. changelog 는 수동 작성 (자동 생성 금지)
- 태그는 main 에서만, 서명 태그 (git tag -s)
- 바이너리는 darwin-arm64, linux-amd64 두 개만
- homebrew tap 은 아직 안 함
- 배포는 GitHub Releases 업로드까지만. 서버 배포 없음
- 버전 상수는 internal/version/version.go 에서 수동 갱신
- 2026-10-20 실수: goreleaser 가 dirty tree 라며 거부. 설정으로 우회하지 말고 먼저 커밋할 것
- 사용자 지시 (2026-10-20): 릴리즈 전에 README 설치 섹션의 버전 숫자 확인

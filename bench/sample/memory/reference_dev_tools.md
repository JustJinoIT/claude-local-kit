---
name: dev-tools-versions
description: 개발 도구 버전표와 공통 환경 규칙
metadata:
  type: reference
---
# 개발 도구 버전 (2026-11-15 기준)
- Node 20.17.0→22.9.0 (2026-10-08 변경)
- Python 3.12.3, Go 1.23.2, Docker 27.3.1
- uv 0.4.18, ruff 0.6.9, pytest 8.3.3, tmux 3.4
- 파이썬 패키지는 uv 로. pip 직접 사용 금지. 가상환경은 .venv
- 2026-10-28 변경: 린터 flake8 → ruff 로 통일
- 테스트는 pytest -x -q 기본
- 서버 공통: 시간대 Asia/Seoul, 로케일 ko_KR.UTF-8
- 크론 쓸 땐 PATH 를 꼭 명시 (모아봇 인증서 장애 참고)
- 배포 스크립트 deploy.sh 는 ~/dev/ops/deploy.sh 하나를 공유
- 키체인 조회: security find-generic-password -s <이름> -w

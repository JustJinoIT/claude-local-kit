---
name: mulgil-demo
description: 물길 데모 서버(외부 VM) 배포·포트·OOM 사고
metadata:
  type: project
---
# 물길 데모 서버
- 데모는 외부 무료 VM (RAM 1GB) 에 배포
- 배포: git pull 후 uvicorn app.main:app --port 9000 --workers 1
- 헬스체크 /healthz
- 서버 크론: 5분마다 /healthz 를 호출해서 슬립 방지 (*/5 * * * *)
- 2026-11-12 OOM 사고: 요약 모델 7B 가 메모리를 못 버팀. 3B 양자화(q4)로 교체. 응답 지연 8초→2초
- 스왑 2GB 추가 (fallocate -l 2G /swapfile)
- 2026-11-15 변경: tmux 실행 → systemd 유닛 mulgil.service (VM 재부팅 후 프로세스가 죽어서)
- 2026-11-18 변경: 포트 9000→9100 (VM 방화벽 정책)
- 데모 URL 은 제출서에 http://demo.mulgil.example.test:9100 로 기재
- 로그 로테이션 안 함
- 제출 후 서버 종료 예정 2026-12-15

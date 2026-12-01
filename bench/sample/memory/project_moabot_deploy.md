---
name: moabot-deploy
description: 모아봇 서버 배포 절차, 포트, 인증서 크론
metadata:
  type: project
---
# 모아봇 서버 배포
- 배포 대상: 두부서버. docker compose 가 아니라 systemd 유닛 moabot.service
- 배포 명령: ./deploy.sh moabot (rsync 후 systemctl restart)
- 2026-09-12 웹훅 전환하면서 nginx 리버스 프록시 추가, 포트 8080
- 2026-10-02 변경: 포트 8080→8443 (TLS 종단을 앱 앞단으로 옮김)
- 인증서는 certbot 이 아니라 acme.sh 사용. 갱신 크론은 매주 월요일 04:20
- 롤백: git revert 후 ./deploy.sh moabot --force
- 헬스체크 URL /health, 응답 본문은 ok-moa
- 배포 후 반드시 journalctl -u moabot -n 50 확인
- 환경변수 파일 /etc/moabot/env (권한 600)
- 2026-10-09 장애: 인증서 갱신 크론이 PATH 문제로 실패. 크론 파일 맨 위에 PATH=/usr/local/bin:/usr/bin 추가해서 해결
- nginx 타임아웃 proxy_read_timeout 60s

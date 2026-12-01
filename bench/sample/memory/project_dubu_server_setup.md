---
name: dubu-server-setup
description: 홈서버 두부서버 하드웨어·OS·SSH·재부팅 설정
metadata:
  type: project
---
# 두부서버 (홈서버)
- 미니PC N100, RAM 16GB, SSD 512GB, Ubuntu 24.04.1
- 호스트명 dubu, 내부 IP 192.168.77.20 (공유기 DHCP 예약)
- 도커 27.3.1, compose v2
- 올라간 것: 모아봇(systemd), 글톡 크론, grafana, 가계부 월말 크론
- SSH 포트 2222, 키 인증만 허용 (PasswordAuthentication no)
- 2026-10-18 변경: SSH 포트 2222→2200 (스캔 로그가 너무 많아서)
- fail2ban maxretry 4, bantime 1h
- 서버 재부팅은 매월 첫째 일요일 05:00 (unattended-upgrades)
- 2026-09-03 팬 소음 문제: BIOS 에서 fan mode 를 Silent 로 변경
- UPS 용량 600VA. 정전 시 안전 종료 스크립트 /usr/local/bin/safe-down.sh
- 시간대는 Asia/Seoul 이어야 크론이 맞음 (글톡 크론 참고)
- 배포는 전부 ~/dev/ops/deploy.sh 로

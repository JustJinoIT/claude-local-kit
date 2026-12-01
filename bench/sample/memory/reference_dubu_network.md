---
name: dubu-network
description: 두부서버 포트 표, 포트포워딩, DDNS, 방화벽
metadata:
  type: reference
---
# 두부서버 네트워크
- 포트 표
  - grafana 3001
  - moabot (nginx) 8443
  - hugo 미리보기 1313
  - 가계부 대시보드 8501 (안 씀)
- 공유기 관리 페이지 192.168.77.1
- DDNS 도메인 dubu.example.test, 갱신 크론 5분 간격
- 포트포워딩: 외부 443 → 내부 8443 (2026-10-02 이후), 외부 2200 → 내부 2200
- 2026-10-02 이전엔 외부 80 → 내부 8080 이었음
- grafana 관리자 비번은 키체인 항목 dubu-grafana
- 방화벽 ufw: allow 2200, 8443, 3001 (3001 은 LAN 만)
- 내부 DNS 는 unbound, 포트 53
- 물길 데모는 외부 VM 이라 이 표에 없음

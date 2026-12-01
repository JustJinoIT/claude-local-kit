---
name: moabot-token-location
description: 모아봇 봇 토큰 보관 위치와 재발급 이력
metadata:
  type: reference
---
# 모아봇 토큰
- 봇 토큰은 파일에 안 둠. 키체인 항목 이름: moabot-bot-token
- 옛 항목 moabot-token 은 2026-09-20 에 삭제함
- 2026-09-20 BotFather 에서 /revoke 후 재발급 (이유: 로그에 토큰 앞 8자리가 찍혀서)
- 서버에서는 /etc/moabot/env 의 MOA_TOKEN 으로 주입
- 조회 명령: security find-generic-password -s moabot-bot-token -w
- 허용 chat id 목록은 allowed_chats.txt (3줄)
- 토큰 로그 마스킹 필터 mask_secrets() 추가 (logging_conf.py)
- 웹훅 시크릿은 별도 항목 moabot-webhook-secret
- 토큰 유출 의심 시 순서: revoke → 키체인 갱신 → 서버 env 교체 → systemctl restart moabot

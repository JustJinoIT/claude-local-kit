---
name: moabot-overview
description: 모아봇(텔레그램 메모/리마인더 봇) 개요와 버그 이력
metadata:
  type: project
---
# 모아봇 개요
- 텔레그램 봇. 메모와 리마인더를 모아 주는 용도. 저장소는 ~/dev/moabot
- 스택: Python 3.12.3, python-telegram-bot 21.4, sqlite (moabot.db)
- 테이블: notes, reminders (reminders.fire_at 은 epoch 초)
- 명령어: /memo /remind /list /done
- 2026-07-03 첫 커밋. 처음엔 롱폴링, 폴링 간격 3초
- 2026-08-14 버그: 리마인더가 9시간 늦게 울림. 원인은 datetime.utcnow() 로 저장한 것. zoneinfo Asia/Seoul 로 고침
- 리마인더는 사용자당 최대 50개로 제한
- 2026-09-12 변경: 롱폴링 폐기, 웹훅 방식으로 전환 (폴링 간격 설정은 삭제함)
- 웹훅 경로는 /hook/moa 로 고정
- 로그 로테이션: maxBytes 5242880, backupCount 3 (logging_conf.py)
- 메시지 길이가 4096자를 넘으면 3500자 단위로 분할 전송
- TODO: /done 명령에서 인라인 버튼 지원
- 서버 배포 관련 내용은 moabot-deploy 참고

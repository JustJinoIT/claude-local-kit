---
name: geultok-cron
description: 글톡 발행 크론 시각, 재시도, 로그, 시간대 버그
metadata:
  type: project
---
# 글톡 크론
- 발행 크론은 두부서버 crontab 에 등록
- 최초 설정: 30 7 * * * (매일 07:30)
- 2026-09-30 변경: 07:30 → 08:15 (출근 알림이랑 겹쳐서). 지금은 15 8 * * *
- 실패 시 재시도 3회, 간격 10분
- 로그: /var/log/geultok/run.log, 7일 지나면 삭제
- 락 파일 /var/lock/geultok.lock (이미 있으면 skip)
- 하루 최대 발행 건수 MAX_PER_DAY=2
- 실행 전 git pull --rebase 필수. 충돌 나면 중단하고 텔레그램 알림
- 알림은 모아봇 웹훅을 거치지 않고 sendMessage 를 직접 호출
- 2026-10-25 버그: 크론이 한 시간씩 어긋남. 서버 TZ 가 UTC 였음. timedatectl set-timezone Asia/Seoul 로 해결
- 크론 환경에서 hugo 경로가 안 잡혀서 /usr/local/bin/hugo 절대경로 사용

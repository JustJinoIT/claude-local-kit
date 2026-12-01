---
name: dubu-backup
description: 두부서버 백업 크론, 보관기간, rsync 사고
metadata:
  type: project
---
# 두부서버 백업 크론
- 크론 파일: /etc/cron.d/dubu-backup
- 매일 03:10 rsync 로 NAS 에 복사 (10 3 * * *)
- NAS 마운트 /mnt/nas/backup (NFS)
- 백업 대상: /srv/data, /etc/moabot, /etc/cron.d, 가계부 sqlite
- 보관 14일
- 2026-11-05 변경: 보관 14일→30일 (NAS 4TB 중 12%만 사용 중이라 여유 있음)
- 디스크 사용률 85% 넘으면 텔레그램 알림 (df 체크 크론, 매시 정각)
- 2026-09-27 사고: rsync --delete 로 NAS 쪽이 비워질 뻔함. 마운트 실패 상태에서 빈 디렉터리를 동기화한 것이 원인. 스크립트 첫 줄에 mountpoint -q 검사 추가
- 복구 테스트는 분기마다, 마지막은 2026-10-01
- 암호화는 안 함. NAS 쪽 스냅샷으로만 보호
- 배포 스크립트와 별개로 백업 스크립트는 /usr/local/bin/dubu-backup.sh

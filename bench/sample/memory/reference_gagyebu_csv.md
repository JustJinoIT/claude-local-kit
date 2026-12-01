---
name: gagyebu-csv-formats
description: 카드 CSV 인코딩·헤더·날짜 형식 정리
metadata:
  type: reference
---
# 카드 CSV 포맷
- 카드A: 인코딩 cp949, 상단 3줄 헤더 건너뜀 (skiprows=3)
- 컬럼 순서: 거래일, 가맹점, 금액, 구분
- 카드A 날짜 형식 %Y.%m.%d
- 카드B: utf-8-sig, 날짜 %Y-%m-%d, 금액에 천단위 쉼표가 있어서 thousands=',' 필요
- 환불은 구분 '취소', 금액 음수
- 해외결제는 원화 환산 후 제공. 환율 열은 무시
- 다운로드 위치 ~/Downloads/card_export_*.csv
- 2026-10-14 변경: 카드A 포맷이 바뀜. skiprows=5, 인코딩 utf-8-sig 로 (cp949 아님)
- 카드B 는 변동 없음

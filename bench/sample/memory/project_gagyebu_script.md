---
name: gagyebu-script
description: 가계부 스크립트(카드 CSV 분류·월말 리포트) 사양과 예산
metadata:
  type: project
---
# 가계부 스크립트
- Python 3.12.3, pandas 2.2.2, openpyxl 3.1.5
- 카드사 CSV 를 읽어 카테고리 자동 분류 후 월말 리포트 xlsx 생성
- 분류 규칙은 rules.yaml (가맹점 부분일치, 위에서부터 첫 매칭)
- 크론: 매월 1일 09:00 (0 9 1 * *), 두부서버에서 실행
- 월 예산: 식비 40만원, 교통 8만원, 구독 예산 6만원
- 2026-10-01 변경: 식비 예산 40만원→45만원 (물가)
- 2026-11-01 변경: 구독 예산 6만원→7만원
- 리포트 출력 위치 ~/Documents/gagyebu/report-YYYYMM.xlsx
- 2026-09-01 버그: 환불 건이 지출로 더해짐. 구분이 '취소' 인 건은 이미 음수인데 abs() 를 쓴 게 원인
- 미분류 비율이 10% 넘으면 리포트 상단에 경고
- 중복 거래 제거 키: (거래일, 가맹점, 금액)
- 개인정보라 저장소는 private, 샘플 CSV 는 합성 데이터
- CSV 포맷은 gagyebu-csv-formats 참고

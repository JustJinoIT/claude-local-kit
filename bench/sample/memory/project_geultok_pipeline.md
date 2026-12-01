---
name: geultok-pipeline
description: 글톡(블로그 자동발행) 파이프라인 구조와 버그
metadata:
  type: project
---
# 글톡 (블로그 자동발행) 파이프라인
- 흐름: topics.csv → 초안 생성 → queue/draft → 검수 → queue/ready → 발행
- 정적 사이트 Hugo 0.128.2, 테마는 paper-mod 포크
- 호스팅은 GitHub Pages, 저장소 이름 geultok-blog
- 초안 생성은 무료 LLM API 두 개를 순서대로 폴백 (llm_chain.py)
- 이미지: 최대 폭 1200px, webp 변환, 품질 82
- 프론트매터 필수 키: title, date, tags, draft
- 2026-08-20 버그: 제목에 콜론이 있으면 YAML 파싱 실패. 제목을 항상 따옴표로 감싸도록 수정
- 슬러그는 한글 그대로 두지 않고 날짜-숫자 형태 (예: 20260820-03)
- 중복 방지: topics.csv 의 hash 열(sha1 앞 10자) 비교
- 사람이 승인하지 않으면 발행되지 않음 (frontmatter 에 approved: true 가 있어야 함)
- 2026-09-18 RSS 피드 /index.xml 추가
- 서버 배포는 따로 안 함. 크론이 로컬 빌드 후 git push

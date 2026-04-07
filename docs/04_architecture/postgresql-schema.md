# PostgreSQL 스키마 구성

## 스키마 이름

- 기준 스키마: `ordinance_articles`
- 목적: 조례 문서, 조, 항, chunk, QA, 실험 결과를 분리 저장

## 핵심 테이블

- `source_records`
  - raw manifest 추적
- `documents`
  - 조례 문서 메타데이터
- `articles`
  - 조문 구조
- `paragraphs`
  - 항/목 텍스트
- `chunks`
  - PostgreSQL text search 대상
- `qa_examples`
  - 평가 질문
- `qa_example_chunks`
  - 정답 chunk 매핑
- `retrieval_runs`
  - 실험 실행 기록
- `retrieval_results`
  - 질의별 검색 결과

## 적재 원칙

1. raw HTML 본문은 파일시스템에 유지한다.
2. DB에는 raw 경로와 해시만 저장한다.
3. 정규화된 조례 본문은 DB에 저장한다.
4. 검색은 `chunks` 테이블의 `search_vector`를 기준으로 수행한다.

## 실행 환경

- 개발용 PostgreSQL은 `docker-compose.yml`로 실행한다.
- 이미지: `pgvector/pgvector:pg17`
- `vector` extension은 초기화 SQL로 활성화한다.
- 실제 접속 정보는 `RAG_POSTGRES_DSN` 또는 `DATABASE_URL`로 주입한다.

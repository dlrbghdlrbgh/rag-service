# 현재 진행 상황

## 1. 현재 상태 요약

- [x] 춘천시 현행 조례 수집 파이프라인 구현
- [x] ELIS raw HTML, 정규화 JSONL, chunk JSONL 생성
- [x] PostgreSQL `ordinance_articles` 스키마 및 적재 CLI 구현
- [x] Docker Compose 기반 PostgreSQL + `pgvector` 개발 환경 구성
- [x] 부칙/문단 중복 ID 이슈 수정
- [x] 초기 QA 데이터셋 v1 작성 및 DB 적재
- [x] Lindera 기반 질의 정규화 및 baseline 재측정
- [x] chunk 문서도 Lindera 기준 term 컬럼으로 재색인

## 2. 완료된 작업

### 프로젝트 구조

- [x] `README.md`를 구조/실행 진입점 중심으로 정리
- [x] `docs/`를 목적별 폴더로 분리
- [x] `src/rag_service/` 기준 코드 구조 생성
- [x] 공통 문서 탐색 규칙을 `AGENT.md`에 정리

### 데이터 수집 및 전처리

- [x] ELIS 기반 춘천시 현행 조례 수집 구현
- [x] raw HTML 저장 및 manifest 기록
- [x] 정규화 JSONL 생성
- [x] 검색용 chunk JSONL 생성

### 데이터베이스

- [x] PostgreSQL `ordinance_articles` 스키마 설계 및 구현
- [x] 적재 CLI 및 검색 CLI 구현
- [x] Docker Compose 기반 개발 DB 구성
- [x] `vector` extension 활성화 확인
- [x] QA 예제 12건 및 정답 chunk 12건 적재 확인

### QA 데이터셋

- [x] QA 데이터셋 작성 가이드 문서 추가
- [x] 초기 QA 데이터셋 `chuncheon_retrieval_qa_v1.jsonl` 생성
- [x] QA 파일과 chunk ID 참조 무결성 검증
- [x] DB `qa_examples`, `qa_example_chunks` 적재

### 검색 평가 기반 구축

- [x] 질문-정답 데이터셋 정리
- [x] 질문과 정답 chunk 매핑 규칙 정리
- [x] DB `qa_examples`, `qa_example_chunks` 적재
- [x] Lindera 기반 명사 중심 질의 정규화 구현
- [x] `db-search`, `db-benchmark-qa`에 질의 정규화 적용
- [x] 정규화 전/후 baseline 비교 및 결과 기록
- [x] `chunks` 형태소 term 컬럼 추가 및 DB 재색인

### 오류 수정

- [x] 부칙 조문이 본칙 조문과 충돌하던 정규화 오류 수정
- [x] 반복 문단 번호로 인한 `paragraph_id`/`chunk_id` 중복 문제 수정
- [x] 정규화 산출물과 DB 적재 결과 재검증 완료

## 3. 현재 보유 데이터 및 검증 상태

- [x] 수집 문서: 춘천시 현행 조례 496건
- [x] raw source record: 501건
- [x] 정규화 문서: 496건
- [x] QA 데이터셋: 12건
- [x] DB 적재 결과 확인
  - `documents`: 496
  - `articles`: 8527
  - `paragraphs`: 14953
  - `chunks`: 15252
  - `qa_examples`: 12
  - `qa_chunk_links`: 12

검증 상태:

- [x] 단위 테스트 통과
- [x] 정규화 데이터 기준 `duplicate_article_ids = 0`
- [x] 정규화 데이터 기준 `duplicate_paragraph_ids = 0`
- [x] chunk 데이터 기준 `duplicate_chunk_ids = 0`
- [x] PostgreSQL `db-search` 실행 확인
- [x] Lindera 정규화 적용 후 QA v1 평균 지표 개선 확인
  - `precision@5`: `0.0 -> 0.475`
  - `recall@5`: `0.0 -> 0.5833`
  - `MRR`: `0.0 -> 0.5278`
- [x] 문서+질의 형태소 기준 통일 후 QA v1 평균 지표 추가 개선 확인
  - `precision@5`: `0.475 -> 0.6444`
  - `recall@5`: `0.5833 -> 0.9167`
  - `MRR`: `0.5278 -> 0.8611`

## 4. 남아 있는 작업

### lexical 검색 후속 개선

- [ ] 정의형 질문의 조항 제목 가중치 보정 검토
- [ ] 조례 간 교차 참조가 많은 질의의 ranking 보정 검토
- [ ] `qa-chuncheon-v1-006` miss 원인 세부 분석

### 후속 개선 준비

- [ ] chunk 단위 개선 필요 여부 검토
- [ ] dense 검색 도입 전 비교 기준선 확정
- [ ] reranker 도입 여부 검토

## 5. 현재 우선순위

- [ ] 정의형 질문 ranking 보정안 설계
- [ ] PostgreSQL lexical 검색 최종 miss 질의 분석
- [ ] dense/reranker 비교 실험 설계

## 6. 주요 참조 문서

- [x] 프로젝트 범위: `docs/00_overview/project-scope.md`
- [x] 추진 계획: `docs/01_requirements/rag-improvement-plan.md`
- [x] 수집 전략: `docs/03_data/elis-chuncheon-collection.md`
- [x] DB 구조: `docs/04_architecture/postgresql-schema.md`
- [x] Docker DB 실행: `docs/04_architecture/postgresql-docker-compose.md`
- [x] 실험 계획: `docs/05_experiments/experiment-plan.md`
- [x] 평가 계획: `docs/06_evaluation/benchmark-plan.md`
- [x] baseline 결과: `docs/06_evaluation/qa-v1-baseline-results.md`
- [x] 질의 정규화 계획: `docs/05_experiments/query-normalization-plan.md`
- [x] 질의 정규화 결과: `docs/06_evaluation/query-normalization-results.md`
- [x] 시행착오: `docs/07_issues/`

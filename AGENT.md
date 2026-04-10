# AGENT Guide

이 문서는 이 저장소에서 작업할 때 문서를 어디서 찾고, 무엇을 어디에 기록해야 하는지 정리한 공통 가이드다.

## 1. 문서 찾는 순서

작업을 시작할 때는 아래 순서로 문서를 확인한다.

1. `README.md`
   - 저장소 구조와 실행 진입점만 확인한다.
   - 연구 배경이나 세부 계획은 `README.md`에 추가하지 않는다.
2. `docs/00_overview/current-status.md`
   - 전체 진행 상황, 완료된 작업, 남은 작업, 현재 우선순위를 확인한다.
3. `docs/00_overview/project-scope.md`
   - 프로젝트 범위와 현재 다루는 문제를 확인한다.
4. `docs/01_requirements/rag-improvement-plan.md`
   - 추진 배경, 목표, 수행 내용을 확인한다.
5. `docs/02_domain/chuncheon-ordinance-domain.md`
   - 조례 도메인 구조와 처리 단위를 확인한다.
6. `docs/03_data/`
   - 데이터 구조, 수집 전략, 원천 데이터 저장 방식을 확인한다.
   - QA 데이터셋 작업이면 `docs/03_data/qa-dataset-guideline.md`를 먼저 확인한다.
7. `docs/04_architecture/`
   - 시스템 구조, PostgreSQL 스키마, Docker Compose 구성을 확인한다.
8. `docs/05_experiments/`
   - 실험 설계, 비교 대상, 실험 진행 계획을 확인한다.
   - 질의 정규화 작업이면 `docs/05_experiments/query-normalization-plan.md`를 먼저 확인한다.
9. `docs/06_evaluation/`
   - 평가 지표와 벤치마크 기준을 확인한다.
10. `docs/07_issues/`
   - 이미 발생한 시행착오, 보류 이슈, 장애 이력을 확인한다.

## 2. 문서 위치 규칙

- `README.md`
  - 프로젝트 구조, 디렉터리 역할, 실행 진입점만 작성한다.
- `docs/00_overview`
  - 프로젝트 범위, 현재 목표, 전체 진행 상황, 큰 방향을 정리한다.
- `docs/01_requirements`
  - 추진 계획, 요구사항, 연구 필요성과 목표를 정리한다.
- `docs/02_domain`
  - 조례 도메인, 조/항 구조, 의미 단위를 정리한다.
- `docs/03_data`
  - 수집 전략, 데이터셋 구조, 원천 데이터 형식을 정리한다.
- `docs/04_architecture`
  - 시스템 구조, DB 구조, 실행 인프라를 정리한다.
- `docs/05_experiments`
  - 실험 계획, 실험 비교안, 실험 결과 해석을 정리한다.
- `docs/06_evaluation`
  - 평가 기준, 지표, 벤치마크 결과를 정리한다.
- `docs/07_issues`
  - 시행착오, 실패 원인, 우회 방법, 보류 결정을 정리한다.

## 3. 시행착오 기록 규칙

시행착오나 장애가 발생하면 `docs/07_issues/` 아래에 기록한다.

- 수집 문제: `docs/07_issues/collection/`
- 정규화/청킹 문제: `docs/07_issues/normalization/`
- DB/적재 문제: `docs/07_issues/database/`
- 검색 품질/쿼리 문제: `docs/07_issues/retrieval/`
- 실행 환경/Docker 문제: `docs/07_issues/operations/`

이슈 문서에는 아래 내용을 포함한다.

1. 문제 현상
2. 발생 조건
3. 원인 분석
4. 임시 조치
5. 후속 조치
6. 관련 파일 또는 관련 명령

## 4. 공통 작성 규칙

- 중복 내용을 여러 문서에 반복 작성하지 않는다.
- 이미 있는 문서를 수정할 수 있으면 새 문서를 남발하지 않는다.
- 하나의 주제는 한 문서가 기준 문서가 되도록 유지한다.
- 실험 결과는 `docs/05_experiments` 또는 `docs/06_evaluation`에 남기고, 실패 이력은 `docs/07_issues`에 남긴다.
- 구조 설명은 `README.md`, 상세 설명은 `docs/`에 둔다.
- 원문 보존 파일은 `data/raw/`, 정규화 산출물은 `data/interim/`, 검색용 산출물은 `data/processed/`에 둔다.

## 5. 코드 및 데이터 작업 규칙

- 현재 1차 lexical 검색은 PostgreSQL `tsvector/tsquery` 기반으로 진행한다.
- PostgreSQL 스키마 기준은 `ordinance_articles`다.
- 개발용 DB는 `docker-compose.yml`로 실행한다.
- raw HTML은 파일로 보존하고, DB에는 정규화 본문과 메타데이터를 적재한다.
- 검색/적재 구조를 바꿀 때는 반드시 관련 문서를 먼저 찾고 수정한다.
- lexical 검색 컬럼을 바꿀 때는 `docs/04_architecture/postgresql-schema.md`와 `docs/06_evaluation/query-normalization-results.md`를 함께 갱신한다.

## 6. 문서 업데이트가 필요한 경우

아래 경우에는 코드 수정과 함께 문서도 갱신한다.

- 디렉터리 구조가 바뀌는 경우
- 데이터 저장 경로가 바뀌는 경우
- 스키마나 테이블 구조가 바뀌는 경우
- 수집 방식이나 정규화 방식이 바뀌는 경우
- 실험 기준이나 평가 지표가 바뀌는 경우
- 시행착오가 새로 발생한 경우

## 7. 현재 기준 문서

- 추진 계획: `docs/01_requirements/rag-improvement-plan.md`
- 전체 진행 상황: `docs/00_overview/current-status.md`
- 데이터 수집: `docs/03_data/elis-chuncheon-collection.md`
- 데이터 구조: `docs/03_data/dataset-schema.md`
- QA 가이드: `docs/03_data/qa-dataset-guideline.md`
- 시스템 구조: `docs/04_architecture/system-architecture.md`
- DB 스키마: `docs/04_architecture/postgresql-schema.md`
- Docker DB 실행: `docs/04_architecture/postgresql-docker-compose.md`
- 실험 계획: `docs/05_experiments/experiment-plan.md`
- 질의 정규화 계획: `docs/05_experiments/query-normalization-plan.md`
- 평가 계획: `docs/06_evaluation/benchmark-plan.md`
- baseline 결과: `docs/06_evaluation/qa-v1-baseline-results.md`
- 질의 정규화 결과: `docs/06_evaluation/query-normalization-results.md`
- DB 형태소 기준: `docs/04_architecture/postgresql-schema.md`
- 보류 이슈: `docs/07_issues/deferred-search-engine-options.md`
- 정규화 시행착오: `docs/07_issues/normalization/chuncheon-supplementary-duplicate-ids.md`
- 검색 시행착오: `docs/07_issues/retrieval/postgresql-tsvector-korean-query-mismatch.md`
- 검색 후속 이슈: `docs/07_issues/retrieval/lindera-query-normalization-remaining-failures.md`

## 8. 작업 전 체크리스트

1. 관련 기준 문서를 찾았는가
2. 이번 변경이 어느 폴더의 문서에 반영돼야 하는가
3. 시행착오라면 `docs/07_issues/`에 남겨야 하는가
4. README가 아니라 docs에 써야 하는 내용은 아닌가
5. 중복 문서를 만들고 있지는 않은가

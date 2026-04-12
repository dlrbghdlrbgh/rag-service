# 형태소 기반 질의 정규화 실험 계획

## 목표

- 한국어 자연어 질문을 PostgreSQL `simple` `tsvector`와 비교 가능한 검색 질의로 정규화한다.
- 문서 인덱스는 그대로 두고 질의만 전처리해 baseline을 회복한다.
- QA v1 12건 기준으로 정규화 전/후 검색 성능을 비교한다.

## 적용 범위

- 입력: 사용자 원문 질문, `articles` 조항 본문 텍스트
- 적용 지점:
  - `db-search`
  - `db-benchmark-qa`
  - `articles` term 컬럼 생성
- 비적용 지점:
  - QA 파일의 질문 및 정답 요약 문장

## 구현 방식

- 기본 분석기: `lindera-python` + `ko-dic`
- 기본 전략:
  - Unicode/공백 정리
  - 명사 계열 토큰 추출
  - 연속 명사 복합어 재조합
  - 길이 1 토큰 제거
  - 중복 토큰 제거
  - 질의 의도 stopword 제거
- 문서 측:
  - `ordinance_title_terms`
  - `article_title_terms`
  - `content_terms`
  - 위 3개 컬럼으로 `search_vector` 생성
- fallback:
  - Lindera 또는 사전 경로가 없으면 규칙 기반 정규화 사용

## 현재 규칙

- 공통 제거:
  - `춘천시`
  - `조례`
  - `지원`
- 질문 문형/일반 표현 제거:
  - `무엇`
  - `누구`
  - `뜻`
  - `내용`
  - `범위`
  - `포함`
  - `수행`
  - `마련`
  - `하나`
  - `증진`
- 정의형 보정:
  - 질문에 `뜻`이 포함되면 첫 핵심 개념 토큰만 유지

## 비교 설정

- parser
  - `plainto_tsquery`
  - `websearch_to_tsquery`
- rank
  - `ts_rank`
  - `ts_rank_cd`

## 산출물

- retrieval 결과:
  - `artifacts/runs/query_normalization/`
- 평가 리포트:
  - `artifacts/reports/query_normalization/`
- 비교 문서:
  - `docs/06_evaluation/query-normalization-results.md`

## 수용 기준

- QA v1 전체 빈 결과 상태를 벗어난다.
- 최소 일부 질의에서 정답 article이 retrieval 결과에 포함된다.
- 정규화 전/후 지표 차이를 문서로 설명할 수 있어야 한다.

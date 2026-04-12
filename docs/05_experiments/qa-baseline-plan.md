# QA v1 Baseline 계획

## 목표

- 현재 구축된 `QA v1` 질문셋으로 PostgreSQL `tsvector` 검색 baseline 성능을 측정한다.
- 단순 질문 중심 QA 셋에서 기준 lexical 검색 설정이 정답 article을 찾는지 확인한다.
- baseline 결과를 기준으로 이후 QA 확장과 dense/reranker 도입 여부를 판단한다.

## 평가 대상

- 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 질문 수: 12건
- 질문 유형:
  - 정의형
  - 대상형
  - 지원/사업형
  - 책무형
  - 시설/명칭형
  - 감면/기준형

## 기본 검색 설정

- 질의 파서: `plainto_tsquery`
  - 사용자 질의를 웹 검색 문법으로 여러 방식 해석하지 않고 일반 텍스트 입력으로 처리한다.
- 랭킹 함수: `ts_rank_cd`
  - 검색어가 더 가까이 모여 있는 article에 가중을 준다.

## 실행 방법

- CLI 명령: `db-benchmark-qa`
- 입력:
  - QA JSONL
  - PostgreSQL `ordinance_articles.articles`
- 출력:
  - retrieval 결과 JSONL
  - 평가 report JSON

## 산출물 위치

- retrieval 결과: `artifacts/runs/qa_baseline/`
- 평가 리포트: `artifacts/reports/qa_baseline/`

## 평가 지표

- `precision@k`
- `recall@k`
- `MRR`

## 해석 기준

- 단순 질문 기준 정답 article이 상위에 안정적으로 노출되는지 확인한다.
- 평균 지표뿐 아니라 질의별 실패 사례를 함께 본다.

## 후속 단계

1. baseline 결과를 확인한다.
2. 실패 사례를 정리한다.
3. QA v2 확장 여부를 결정한다.
4. 필요 시 dense 검색 또는 reranker 비교 계획으로 확장한다.

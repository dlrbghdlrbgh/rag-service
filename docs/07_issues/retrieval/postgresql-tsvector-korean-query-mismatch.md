# PostgreSQL tsvector 한국어 질의 불일치 이슈

## 문제 현상

- QA v1 baseline 측정에서 `plainto_tsquery`, `websearch_to_tsquery`, `ts_rank`, `ts_rank_cd` 4개 조합 모두 평균 지표가 0.0으로 나왔다.
- retrieval 결과 JSONL을 보면 모든 질의의 `retrieved_chunk_ids`가 빈 배열이었다.

## 발생 조건

- PostgreSQL `simple` text search 설정 사용
- 한국어 자연어 질문을 그대로 `plainto_tsquery` 또는 `websearch_to_tsquery`에 입력
- 질의 예시:
  - `춘천시 양육비 이행확보 지원 조례에서 지원대상은 누구인가`
  - `강원관광재단은 어떤 사업을 수행하는가`

## 원인 분석

- 문서 쪽 `to_tsvector('simple', ...)`는 `춘천시`, `양육비`, `이행확보`, `지원에`, `조례`처럼 저장된다.
- 질문 쪽 `plainto_tsquery('simple', ...)`는 `지원`, `조례에서`, `지원대상은`, `누구인가`처럼 조사와 어미가 붙은 토큰으로 생성된다.
- 따라서 질문 토큰과 문서 토큰이 거의 일치하지 않아 `@@` 조건에서 매칭이 전부 실패한다.
- 현재 병목은 `rank` 함수보다 query normalization 및 한국어 형태소 처리 부재에 있다.

## 확인 결과

- 자연어 질문 baseline 결과: 4개 설정 모두 `precision@5 = 0.0`, `recall@5 = 0.0`, `MRR = 0.0`
- 축약 질의는 매칭된다.
  - `춘천시 양육비 이행확보`
  - `강원관광재단 사업`

## 임시 판단

- 현재 `simple` text search를 자연어 질문 baseline으로 직접 쓰는 방식은 그대로 유지하기 어렵다.

## 후속 조치

1. query normalization 규칙 검토
2. 한국어 형태소 기반 text search 전략 검토
3. baseline 재측정 후 `QA v1` 성능 비교

## 관련 파일 및 산출물

- `src/rag_service/retrieval/lexical/postgresql_tsv.py`
- `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- `artifacts/reports/qa_baseline/`
- `artifacts/runs/qa_baseline/`

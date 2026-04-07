# QA v1 Baseline 결과

## 실행 대상

- 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 질문 수: 12건
- 검색 대상: `ordinance_articles.chunks`
- 평가 지표: `precision@5`, `recall@5`, `MRR`

## 비교 설정 및 결과

| parser | rank | precision@5 | recall@5 | MRR |
| --- | --- | ---: | ---: | ---: |
| `plainto_tsquery` | `ts_rank_cd` | 0.0 | 0.0 | 0.0 |
| `plainto_tsquery` | `ts_rank` | 0.0 | 0.0 | 0.0 |
| `websearch_to_tsquery` | `ts_rank_cd` | 0.0 | 0.0 | 0.0 |
| `websearch_to_tsquery` | `ts_rank` | 0.0 | 0.0 | 0.0 |

## 결과 해석

- QA v1 자연어 질문 그대로 검색하면 4개 설정 모두 정답 chunk를 한 건도 찾지 못했다.
- 현재 baseline에서는 parser 또는 rank 함수 차이보다 query 정규화 문제가 더 크다.
- PostgreSQL `simple` text search 자체가 완전히 동작하지 않는 것은 아니다.
- 예를 들어 조사와 어미를 제거한 축약 질의는 검색이 된다.
  - `춘천시 양육비 이행확보`
  - `강원관광재단 사업`

## 산출물

- report JSON
  - `artifacts/reports/qa_baseline/plainto_ts_rank_cd_k5.json`
  - `artifacts/reports/qa_baseline/plainto_ts_rank_k5.json`
  - `artifacts/reports/qa_baseline/websearch_ts_rank_cd_k5.json`
  - `artifacts/reports/qa_baseline/websearch_ts_rank_k5.json`
- retrieval JSONL
  - `artifacts/runs/qa_baseline/`

## 현재 판단

- 현재 `simple` 기반 자연어 질의 baseline은 실사용 QA 평가 기준으로는 부적합하다.
- 다음 단계는 query normalization 또는 한국어 형태소 기반 text search 전략 검토다.

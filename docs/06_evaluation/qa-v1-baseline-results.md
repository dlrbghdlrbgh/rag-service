# QA v1 Baseline 결과

## 실행 대상

- 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 질문 수: 12건
- 검색 대상: `ordinance_articles.articles`
- 평가 단위: `article_id`
- 평가 지표: `precision@5`, `recall@5`, `MRR`
- 질의 정규화: `rule-based-fallback`

## 비교 설정 및 결과

| parser | rank | precision@5 | recall@5 | MRR |
| --- | --- | ---: | ---: | ---: |
| `plainto_tsquery` | `ts_rank_cd` | 0.1667 | 0.1667 | 0.1667 |
| `plainto_tsquery` | `ts_rank` | 0.1667 | 0.1667 | 0.1667 |
| `websearch_to_tsquery` | `ts_rank_cd` | 0.1667 | 0.1667 | 0.1667 |
| `websearch_to_tsquery` | `ts_rank` | 0.1667 | 0.1667 | 0.1667 |

## 결과 해석

- QA JSONL은 DB에 적재하지 않고 파일에서 읽는다.
- 정답 기준은 `relevant_article_ids`, 검색 결과 기준은 `retrieved_article_ids`다.
- 현재 설정에서는 12건 중 2건이 상위 5개 결과 안에 정답 article을 포함한다.
- 다음 단계는 한국어 형태소 사전 경로 설정과 article 본문 term 품질 점검이다.

## 산출물

- report JSON
  - `artifacts/reports/qa_baseline/plainto_ts_rank_cd_k5.json`
  - `artifacts/reports/qa_baseline/plainto_ts_rank_k5.json`
  - `artifacts/reports/qa_baseline/websearch_ts_rank_cd_k5.json`
  - `artifacts/reports/qa_baseline/websearch_ts_rank_k5.json`
- retrieval JSONL
  - `artifacts/runs/qa_baseline/`

산출물은 `qa_baseline` 경로만 기준으로 관리한다.

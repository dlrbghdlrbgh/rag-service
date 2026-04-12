# 질의 정규화 결과

## 실행 대상

- 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 질문 수: 12건
- 검색 대상: `ordinance_articles.articles`
- 평가 단위: `article_id`
- 질의 정규화: `rule-based-fallback`

## 설정별 결과

| parser | rank | precision@5 | recall@5 | MRR |
| --- | --- | ---: | ---: | ---: |
| `plainto_tsquery` | `ts_rank_cd` | 0.1667 | 0.1667 | 0.1667 |
| `plainto_tsquery` | `ts_rank` | 0.1667 | 0.1667 | 0.1667 |
| `websearch_to_tsquery` | `ts_rank_cd` | 0.1667 | 0.1667 | 0.1667 |
| `websearch_to_tsquery` | `ts_rank` | 0.1667 | 0.1667 | 0.1667 |

## 해석

- 현재 로컬 실행에서는 `RAG_LINDERA_KO_DIC_PATH`가 설정되지 않아 rule-based fallback 정규화를 사용한다.
- QA 파일은 `data/qa/chuncheon_retrieval_qa_v1.jsonl`에서 읽고, 정답 article은 `relevant_article_ids`로 비교한다.
- 상위 5개 결과 안에 정답 article이 포함된 질의는 2건이다.
- 한국어 형태소 사전 경로를 설정한 뒤 `articles` term 컬럼을 재생성하면 같은 QA 파일로 결과를 다시 비교할 수 있다.

## 성공 사례

- `qa-chuncheon-v1-001`
  - 원문: `춘천시 양육비 이행확보 지원 조례에서 지원대상은 누구인가?`
  - 정규화: `양육비 이행확보 지원대상`
  - 정답 article 1위
- `qa-chuncheon-v1-011`
  - 원문: `춘천시 아동복지 증진 조례의 목적은 무엇인가?`
  - 정규화: `아동복지 목적`
  - 정답 article 1위

## 산출물

- 보고서:
  - `artifacts/reports/query_normalization/plainto_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/plainto_ts_rank_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_k5.json`
- retrieval 결과:
  - `artifacts/runs/query_normalization/`

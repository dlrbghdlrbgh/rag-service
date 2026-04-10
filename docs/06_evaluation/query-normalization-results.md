# 질의 정규화 전후 비교 결과

## 비교 대상

- 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 질문 수: 12건
- 검색 대상: `ordinance_articles.chunks`
- 정규화 전: 자연어 질문 그대로 `plainto_tsquery` / `websearch_to_tsquery`
- 정규화 후: Lindera 기반 명사 중심 질의 정규화

## 평균 지표 비교

| 구분 | precision@5 | recall@5 | MRR |
| --- | ---: | ---: | ---: |
| 정규화 전 | 0.0 | 0.0 | 0.0 |
| 질의만 정규화 | 0.475 | 0.5833 | 0.5278 |
| 문서+질의 정규화 | 0.6444 | 0.9167 | 0.8611 |

## 설정별 결과

| parser | rank | precision@5 | recall@5 | MRR |
| --- | --- | ---: | ---: | ---: |
| `plainto_tsquery` | `ts_rank_cd` | 0.6444 | 0.9167 | 0.8611 |
| `plainto_tsquery` | `ts_rank` | 0.6444 | 0.9167 | 0.8194 |
| `websearch_to_tsquery` | `ts_rank_cd` | 0.6444 | 0.9167 | 0.8611 |
| `websearch_to_tsquery` | `ts_rank` | 0.6444 | 0.9167 | 0.8194 |

## 해석

- 12건 전체가 빈 결과였던 baseline에서 벗어났다.
- 문서와 질의의 형태소 기준을 맞춘 뒤 정답 chunk 포함 질의가 11건으로 늘었다.
- 빈 결과 질의는 0건이 됐다.
- `ts_rank_cd`가 `ts_rank`보다 MRR에서 더 높게 나왔다.
- 현재 병목은 형태소 불일치보다 정의형 질문의 ranking이다.

## 성공 사례

- `qa-chuncheon-v1-001`
  - 원문: `춘천시 양육비 이행확보 지원 조례에서 지원대상은 누구인가?`
  - 정규화: `양육비 이행확보 지원대상`
  - 정답 chunk 1위
- `qa-chuncheon-v1-002`
  - 원문: `춘천시 양육비 이행확보 지원사업에는 어떤 내용이 포함되는가?`
  - 정규화: `양육비 이행확보 지원사업`
  - 정답 chunk 1위
- `qa-chuncheon-v1-004`
  - 원문: `강원관광재단은 어떤 사업을 수행하는가?`
  - 정규화: `강원관광재단 사업`
  - 정답 chunk 1위
- `qa-chuncheon-v1-006`
  - 원문: `춘천시 사회적경제 육성 및 지원 조례에서 사회적경제는 무엇을 뜻하는가?`
  - 정규화: `사회적경제`
  - 문서 재정규화 후에도 정답 chunk가 상위 5위 밖에 머문다.

## 남은 실패 유형

- 현재 주요 실패는 사실상 1건이다.
- 예:
  - `qa-chuncheon-v1-006`
    - 정의형 질문인데 `사회적경제` 키워드가 여러 조항에 넓게 퍼져 있어 제2조 정의 조항이 1위로 오르지 못함
  - `qa-chuncheon-v1-009`
    - 정답은 맞게 포함되지만 관련 조례 간 교차 참조 때문에 3위에 위치함

## 산출물

- 보고서:
  - `artifacts/reports/query_normalization/plainto_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/plainto_ts_rank_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_k5.json`
- retrieval 결과:
  - `artifacts/runs/query_normalization/`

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
| 정규화 후 | 0.475 | 0.5833 | 0.5278 |

## 설정별 결과

| parser | rank | precision@5 | recall@5 | MRR |
| --- | --- | ---: | ---: | ---: |
| `plainto_tsquery` | `ts_rank_cd` | 0.475 | 0.5833 | 0.5278 |
| `plainto_tsquery` | `ts_rank` | 0.475 | 0.5833 | 0.5278 |
| `websearch_to_tsquery` | `ts_rank_cd` | 0.475 | 0.5833 | 0.5278 |
| `websearch_to_tsquery` | `ts_rank` | 0.475 | 0.5833 | 0.5278 |

## 해석

- 12건 전체가 빈 결과였던 baseline에서 벗어났다.
- 정답 chunk가 retrieval 결과에 포함된 질의는 7건이다.
- 빈 결과 질의는 4건으로 줄었다.
- parser와 rank 함수 차이는 현재 질의셋에서는 거의 나타나지 않았다.
- 현재 병목은 랭킹보다 질의 압축과 법령 용어 선택에 있다.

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
  - 정답 chunk 3위

## 남은 실패 유형

- 질문 문형에서 유도된 일반 명사는 제거했지만, 조항 단위와 정확히 맞지 않는 질의가 남아 있다.
- 예:
  - `양육비 이행확보 시장`
    - 관련 조항은 맞지만 정답 문단이 아닌 같은 조의 다른 문단이 조회됨
  - `사회적경제 활성화 춘천시장 책무`
    - 현재는 빈 결과
  - `장기등 인체조직 기증자 안식공원 관리비 면제`
    - 질의가 길어 AND 조건이 과도하게 엄격함

## 산출물

- 보고서:
  - `artifacts/reports/query_normalization/plainto_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/plainto_ts_rank_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_cd_k5.json`
  - `artifacts/reports/query_normalization/websearch_ts_rank_k5.json`
- retrieval 결과:
  - `artifacts/runs/query_normalization/`

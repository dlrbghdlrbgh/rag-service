# 평가 계획

## 목표

- 같은 질문셋으로 검색 전략의 품질을 반복 비교할 수 있게 한다.

## 기본 지표

- `precision@k`
- `recall@k`
- `MRR`

## 평가 입력

- 질문
- 정규화 질문
- 관련 검색 단위 ID 목록
- 실제 검색 결과 ID 목록
- 초기 질문셋: `data/qa/chuncheon_retrieval_qa_v1.jsonl`
- 현재 DB benchmark 단위: `articles.article_id`
- 현재 DB 질의 파서: `plainto_tsquery`
- 현재 DB 랭킹 함수: `ts_rank_cd`
- QA 데이터셋은 DB가 아니라 JSONL 파일에서 읽는다.

## 산출물

- 개별 질의별 지표
- 개별 질의별 `raw_query`, `normalized_query`, `normalized_tokens`
- 평균 지표
- 실험 설정 요약

# 실험 계획

## 1차 실험 범위

- PostgreSQL text search 기반 article 단위 lexical 검색 결과 확인
- 질문-정답 데이터셋으로 retrieval 성능 계산
- QA v1 baseline 비교 실행
- term 컬럼 기반 `search_vector`와 질의 정규화 적용 상태 확인

## 비교 축

- 검색 단위: `articles.article_id`
- 질의 파서: `plainto_tsquery` vs `websearch_to_tsquery`
- 랭킹 기준: `ts_rank` vs `ts_rank_cd`
- 질의 입력: 현재 정규화된 질문

## 후속 실험 이슈

- BM25 확장 도입
- dense 검색 연결
- hybrid 검색 및 reranker 결합

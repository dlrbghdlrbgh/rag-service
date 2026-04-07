# 실험 계획

## 1차 실험 범위

- 조/항 기반 청킹 전략 정리
- PostgreSQL text search 기반 lexical 검색 결과 확인
- 질문-정답 데이터셋으로 retrieval 성능 계산
- QA v1 baseline 비교 실행
- Lindera 기반 질의 정규화 전/후 비교

## 비교 축

- 청킹 단위: `조` vs `조 + 항`
- 질의 파서: `plainto_tsquery` vs `websearch_to_tsquery`
- 랭킹 기준: `ts_rank` vs `ts_rank_cd`
- 질의 입력: 원문 질문 vs 형태소 기반 정규화 질문

## 후속 실험 이슈

- BM25 확장 도입
- dense 검색 연결
- hybrid 검색 및 reranker 결합

# 별도 이슈: 검색엔진 확장 검토

## 현재 결정

- 1차 lexical 검색은 PostgreSQL 기본 text search로 진행한다.

## 후속 검토 대상

- PostgreSQL BM25 확장
- OpenSearch 기반 hybrid 검색
- vector store 및 dense 검색 결합 전략

## 재검토 조건

- `tsvector` 기반 검색 결과가 법률 문서 질의응답에 충분하지 않을 때
- dense 검색 또는 reranker 도입이 필요할 때
- 운영형 인덱스 구조가 필요할 때

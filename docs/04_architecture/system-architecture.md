# 시스템 아키텍처 초안

## 구성 요소

- `ingestion.sources.elis`: ELIS 원문 수집
- `preprocessing`: 조례 원문 정규화와 청킹
- `retrieval.lexical`: PostgreSQL `tsvector` 기반 검색 계획 생성
- `retrieval.dense`: 후속 확장을 위한 인터페이스 자리
- `retrieval.hybrid`: lexical/dense 결합 인터페이스 자리
- `evaluation`: 검색 결과와 정답셋 비교
- `interfaces.cli`: 실험 실행 진입점

## 데이터 흐름

1. 원천 조례 문서를 수집한다.
2. 원문 HTML과 manifest를 보존한다.
3. 조/항 구조를 유지한 채 정규화 문서와 청크를 생성한다.
4. 청크를 PostgreSQL 검색 테이블에 적재한다.
5. 질의를 검색 계획으로 변환한다.
6. 검색 결과를 질문-정답 데이터셋과 비교한다.
7. 결과를 `artifacts/`에 저장한다.

## 설계 원칙

- 검색엔진과 서비스 로직은 인터페이스로 분리한다.
- 원문 스키마와 검색 스키마를 분리하되 `chunk_id`로 연결한다.
- 실험 코드와 재사용 코드의 역할을 구분한다.

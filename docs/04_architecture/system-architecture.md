# 시스템 아키텍처 초안

## 구성 요소

- `ingestion.sources.elis`: ELIS 원문 수집
- `preprocessing`: 조례 원문 정규화와 검색 단위 생성
- `retrieval.lexical`: PostgreSQL `tsvector` 기반 검색 계획 생성
- `retrieval.dense`: 후속 확장을 위한 인터페이스 자리
- `retrieval.hybrid`: lexical/dense 결합 인터페이스 자리
- `evaluation`: 검색 결과와 정답셋 비교
- `interfaces.cli`: 실험 실행 진입점

## 데이터 흐름

1. 원천 조례 문서를 수집한다.
2. 원문 HTML과 manifest를 보존한다.
3. 조/항 구조를 유지한 채 정규화 문서를 생성한다.
4. PostgreSQL에는 조항 단위로 본문, `tsvector`, 임베딩 저장 컬럼을 적재한다.
5. 질의를 검색 계획으로 변환한다.
6. 검색 결과를 질문-정답 데이터셋과 비교한다.
7. 결과를 `artifacts/`에 저장한다.

## 설계 원칙

- 검색엔진과 서비스 로직은 인터페이스로 분리한다.
- DB 검색 단위는 `articles.article_id`로 통일한다.
- 실험 코드와 재사용 코드의 역할을 구분한다.

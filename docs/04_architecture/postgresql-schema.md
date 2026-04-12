# PostgreSQL 스키마 구성

## 스키마 이름

- 기준 스키마: `ordinance_articles`
- 목적: 원천 record, 조례 문서, 조항 단위 검색 데이터를 저장

## 핵심 테이블

- `source_records`
  - raw manifest 추적
- `documents`
  - 조례 문서 메타데이터
- `articles`
  - 조항 단위 본문, `tsvector` 검색 컬럼, 임베딩 저장 컬럼

## 적재 원칙

1. raw HTML 본문은 파일시스템에 유지한다.
2. DB에는 raw 경로와 해시만 저장한다.
3. 정규화된 조례 본문은 조항 단위로 `articles.content`에 저장한다.
4. 검색은 `articles.search_vector`를 기준으로 수행한다.
5. `search_vector`는 raw 본문이 아니라 형태소 기반 term 컬럼으로 생성한다.
6. Dense 검색용 임베딩은 `articles.embedding`에 저장한다.
7. QA 데이터셋과 실험 결과 파일은 DB 테이블이 아니라 파일시스템에 저장한다.

## 검색 컬럼 구성

- `ordinance_title_terms`
  - 조례명에서 Lindera 기준 명사형 복합어를 추출한 검색용 텍스트
- `article_title_terms`
  - 조문 제목에서 추출한 검색용 텍스트
- `content_terms`
  - 조항 본문에서 추출한 검색용 텍스트
- `search_vector`
  - 위 3개 term 컬럼을 `to_tsvector('simple', ...)`로 결합한 generated column
- `embedding`
  - 조항 단위 임베딩을 저장하는 nullable `vector` 컬럼
- `embedding_model`, `embedded_at`
  - 임베딩 생성 모델과 생성 시각

즉 현재 lexical 검색은 다음 순서로 동작한다.

1. raw 조례 본문 적재
2. 조항 단위 `articles.content` 생성
3. Lindera 기반 term 컬럼 생성
4. term 컬럼으로 `search_vector` 생성
5. 질의도 같은 Lindera 기준으로 정규화

## 실행 환경

- 개발용 PostgreSQL은 `docker-compose.yml`로 실행한다.
- 이미지: `pgvector/pgvector:pg17`
- `vector` extension은 초기화 SQL로 활성화한다.
- 실제 접속 정보는 `RAG_POSTGRES_DSN` 또는 `DATABASE_URL`로 주입한다.

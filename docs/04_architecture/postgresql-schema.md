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

## 컬럼 설명

### `source_records`

| 컬럼 | 설명 |
| --- | --- |
| `source_record_id` | 원천 수집 레코드 식별자 |
| `kind` | 원천 레코드 유형: `listing` 또는 `detail` |
| `source_url` | 원천 데이터를 수집한 URL |
| `local_path` | 원천 파일의 로컬 저장 경로 |
| `sha256` | 원천 파일 내용의 SHA-256 해시 |
| `fetched_at` | 원천 데이터를 수집한 시각 |
| `metadata` | 원천 수집 단계의 추가 메타데이터 |

### `documents`

| 컬럼 | 설명 |
| --- | --- |
| `document_id` | 조례 문서 식별자 |
| `ordinance_title` | 조례명 |
| `source_uri` | 조례 상세 원문 URI |
| `detail_source_record_id` | 상세 원문 `source_records` 참조 ID |
| `effective_date` | 조례 시행일 |
| `department` | 담당 부서명 |
| `phone` | 담당 부서 연락처 |
| `enactment_line` | 제정·개정 이력 원문 문자열 |
| `metadata` | 조례 문서 추가 메타데이터 |
| `created_at` | DB 레코드 생성 시각 |
| `updated_at` | DB 레코드 최종 갱신 시각 |

### `articles`

| 컬럼 | 설명 |
| --- | --- |
| `article_id` | 조항 식별자: `document_id`와 `article_no`를 결합한 값 |
| `document_id` | 소속 조례 문서 식별자 |
| `article_no` | 조 번호 |
| `article_title` | 조 제목 |
| `article_order` | 문서 안에서의 조항 순서 |
| `content` | 조항 본문 텍스트 |
| `is_supplementary` | 부칙 조항 여부 |
| `metadata` | 조항 추가 메타데이터 |
| `embedding` | 조항 단위 dense 검색용 임베딩 벡터 |
| `embedding_model` | 임베딩 생성에 사용한 모델명 |
| `embedded_at` | 임베딩 생성 시각 |
| `created_at` | DB 레코드 생성 시각 |
| `updated_at` | DB 레코드 최종 갱신 시각 |
| `ordinance_title_terms` | 조례명에서 추출한 검색용 term 텍스트 |
| `article_title_terms` | 조 제목에서 추출한 검색용 term 텍스트 |
| `content_terms` | 조항 본문에서 추출한 검색용 term 텍스트 |
| `search_vector` | term 컬럼을 결합한 PostgreSQL `tsvector` 검색 컬럼 |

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

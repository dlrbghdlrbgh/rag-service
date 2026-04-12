from rag_service.database.settings import PostgresSettings


def build_schema_ddl(settings: PostgresSettings) -> str:
    schema = settings.schema_name
    return f"""
CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS {schema};

CREATE TABLE IF NOT EXISTS {schema}.source_records (
    source_record_id text PRIMARY KEY,
    kind text NOT NULL CHECK (kind IN ('listing', 'detail')),
    source_url text NOT NULL,
    local_path text NOT NULL UNIQUE,
    sha256 text NOT NULL,
    fetched_at timestamptz NOT NULL,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb
);

CREATE TABLE IF NOT EXISTS {schema}.documents (
    document_id text PRIMARY KEY,
    ordinance_title text NOT NULL,
    source_uri text,
    detail_source_record_id text REFERENCES {schema}.source_records(source_record_id),
    effective_date date,
    department text,
    phone text,
    enactment_line text,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS {schema}.articles (
    article_id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES {schema}.documents(document_id) ON DELETE CASCADE,
    article_no text NOT NULL,
    article_title text NOT NULL DEFAULT '',
    article_order integer NOT NULL,
    content text NOT NULL DEFAULT '',
    is_supplementary boolean NOT NULL DEFAULT false,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb,
    embedding vector,
    embedding_model text,
    embedded_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (document_id, article_no)
);

ALTER TABLE {schema}.articles
    ADD COLUMN IF NOT EXISTS content text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS ordinance_title_terms text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS article_title_terms text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS content_terms text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS embedding vector,
    ADD COLUMN IF NOT EXISTS embedding_model text,
    ADD COLUMN IF NOT EXISTS embedded_at timestamptz,
    ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now(),
    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();

DROP INDEX IF EXISTS idx_{schema}_articles_search_vector;

ALTER TABLE {schema}.articles
    DROP COLUMN IF EXISTS search_vector;

ALTER TABLE {schema}.articles
    ADD COLUMN IF NOT EXISTS search_vector tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('simple', coalesce(ordinance_title_terms, '')), 'A') ||
        setweight(to_tsvector('simple', coalesce(article_title_terms, '')), 'B') ||
        setweight(to_tsvector('simple', coalesce(content_terms, '')), 'C')
    ) STORED;

COMMENT ON COLUMN {schema}.source_records.source_record_id IS '원천 수집 레코드 식별자';
COMMENT ON COLUMN {schema}.source_records.kind IS '원천 레코드 유형: listing 또는 detail';
COMMENT ON COLUMN {schema}.source_records.source_url IS '원천 데이터를 수집한 URL';
COMMENT ON COLUMN {schema}.source_records.local_path IS '원천 파일의 로컬 저장 경로';
COMMENT ON COLUMN {schema}.source_records.sha256 IS '원천 파일 내용의 SHA-256 해시';
COMMENT ON COLUMN {schema}.source_records.fetched_at IS '원천 데이터를 수집한 시각';
COMMENT ON COLUMN {schema}.source_records.metadata IS '원천 수집 단계의 추가 메타데이터';

COMMENT ON COLUMN {schema}.documents.document_id IS '조례 문서 식별자';
COMMENT ON COLUMN {schema}.documents.ordinance_title IS '조례명';
COMMENT ON COLUMN {schema}.documents.source_uri IS '조례 상세 원문 URI';
COMMENT ON COLUMN {schema}.documents.detail_source_record_id IS '상세 원문 source_records 참조 ID';
COMMENT ON COLUMN {schema}.documents.effective_date IS '조례 시행일';
COMMENT ON COLUMN {schema}.documents.department IS '담당 부서명';
COMMENT ON COLUMN {schema}.documents.phone IS '담당 부서 연락처';
COMMENT ON COLUMN {schema}.documents.enactment_line IS '제정·개정 이력 원문 문자열';
COMMENT ON COLUMN {schema}.documents.metadata IS '조례 문서 추가 메타데이터';
COMMENT ON COLUMN {schema}.documents.created_at IS 'DB 레코드 생성 시각';
COMMENT ON COLUMN {schema}.documents.updated_at IS 'DB 레코드 최종 갱신 시각';

COMMENT ON COLUMN {schema}.articles.article_id IS '조항 식별자: document_id와 article_no를 결합한 값';
COMMENT ON COLUMN {schema}.articles.document_id IS '소속 조례 문서 식별자';
COMMENT ON COLUMN {schema}.articles.article_no IS '조 번호';
COMMENT ON COLUMN {schema}.articles.article_title IS '조 제목';
COMMENT ON COLUMN {schema}.articles.article_order IS '문서 안에서의 조항 순서';
COMMENT ON COLUMN {schema}.articles.content IS '조항 본문 텍스트';
COMMENT ON COLUMN {schema}.articles.is_supplementary IS '부칙 조항 여부';
COMMENT ON COLUMN {schema}.articles.metadata IS '조항 추가 메타데이터';
COMMENT ON COLUMN {schema}.articles.embedding IS '조항 단위 dense 검색용 임베딩 벡터';
COMMENT ON COLUMN {schema}.articles.embedding_model IS '임베딩 생성에 사용한 모델명';
COMMENT ON COLUMN {schema}.articles.embedded_at IS '임베딩 생성 시각';
COMMENT ON COLUMN {schema}.articles.created_at IS 'DB 레코드 생성 시각';
COMMENT ON COLUMN {schema}.articles.updated_at IS 'DB 레코드 최종 갱신 시각';
COMMENT ON COLUMN {schema}.articles.ordinance_title_terms IS '조례명에서 추출한 검색용 term 텍스트';
COMMENT ON COLUMN {schema}.articles.article_title_terms IS '조 제목에서 추출한 검색용 term 텍스트';
COMMENT ON COLUMN {schema}.articles.content_terms IS '조항 본문에서 추출한 검색용 term 텍스트';
COMMENT ON COLUMN {schema}.articles.search_vector IS 'term 컬럼을 결합한 PostgreSQL tsvector 검색 컬럼';

CREATE INDEX IF NOT EXISTS idx_{schema}_documents_title
    ON {schema}.documents (ordinance_title);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_document_article
    ON {schema}.articles (document_id, article_no);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_document_order
    ON {schema}.articles (document_id, article_order);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_search_vector
    ON {schema}.articles USING GIN (search_vector);
""".strip()

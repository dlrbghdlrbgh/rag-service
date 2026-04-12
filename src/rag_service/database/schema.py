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

CREATE INDEX IF NOT EXISTS idx_{schema}_documents_title
    ON {schema}.documents (ordinance_title);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_document_article
    ON {schema}.articles (document_id, article_no);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_document_order
    ON {schema}.articles (document_id, article_order);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_search_vector
    ON {schema}.articles USING GIN (search_vector);
""".strip()

from rag_service.database.settings import PostgresSettings


def build_schema_ddl(settings: PostgresSettings) -> str:
    schema = settings.schema_name
    return f"""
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
    is_supplementary boolean NOT NULL DEFAULT false,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb,
    UNIQUE (document_id, article_no)
);

CREATE TABLE IF NOT EXISTS {schema}.paragraphs (
    paragraph_id text PRIMARY KEY,
    article_id text NOT NULL REFERENCES {schema}.articles(article_id) ON DELETE CASCADE,
    document_id text NOT NULL REFERENCES {schema}.documents(document_id) ON DELETE CASCADE,
    paragraph_no text NOT NULL,
    paragraph_order integer NOT NULL,
    content text NOT NULL,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb,
    UNIQUE (article_id, paragraph_no)
);

CREATE TABLE IF NOT EXISTS {schema}.chunks (
    chunk_id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES {schema}.documents(document_id) ON DELETE CASCADE,
    article_id text REFERENCES {schema}.articles(article_id) ON DELETE SET NULL,
    paragraph_id text REFERENCES {schema}.paragraphs(paragraph_id) ON DELETE SET NULL,
    chunk_type text NOT NULL CHECK (chunk_type IN ('article', 'paragraph', 'supplementary')),
    ordinance_title text NOT NULL,
    article_no text,
    article_title text,
    paragraph_no text,
    content text NOT NULL,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb
);

ALTER TABLE {schema}.chunks
    ADD COLUMN IF NOT EXISTS ordinance_title_terms text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS article_title_terms text NOT NULL DEFAULT '',
    ADD COLUMN IF NOT EXISTS content_terms text NOT NULL DEFAULT '';

DROP INDEX IF EXISTS idx_{schema}_chunks_search_vector;

ALTER TABLE {schema}.chunks
    DROP COLUMN IF EXISTS search_vector;

ALTER TABLE {schema}.chunks
    ADD COLUMN IF NOT EXISTS search_vector tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('simple', coalesce(ordinance_title_terms, '')), 'A') ||
        setweight(to_tsvector('simple', coalesce(article_title_terms, '')), 'B') ||
        setweight(to_tsvector('simple', coalesce(content_terms, '')), 'C')
    ) STORED;

CREATE TABLE IF NOT EXISTS {schema}.qa_examples (
    query_id text PRIMARY KEY,
    question text NOT NULL,
    reference_answer text,
    metadata jsonb NOT NULL DEFAULT '{{}}'::jsonb
);

CREATE TABLE IF NOT EXISTS {schema}.qa_example_chunks (
    query_id text NOT NULL REFERENCES {schema}.qa_examples(query_id) ON DELETE CASCADE,
    chunk_id text NOT NULL REFERENCES {schema}.chunks(chunk_id) ON DELETE CASCADE,
    PRIMARY KEY (query_id, chunk_id)
);

CREATE TABLE IF NOT EXISTS {schema}.retrieval_runs (
    run_id text PRIMARY KEY,
    run_name text NOT NULL,
    query_parser text NOT NULL,
    rank_function text NOT NULL,
    top_k integer NOT NULL,
    notes text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS {schema}.retrieval_results (
    run_id text NOT NULL REFERENCES {schema}.retrieval_runs(run_id) ON DELETE CASCADE,
    query_id text NOT NULL REFERENCES {schema}.qa_examples(query_id) ON DELETE CASCADE,
    chunk_id text NOT NULL REFERENCES {schema}.chunks(chunk_id) ON DELETE CASCADE,
    rank integer NOT NULL,
    score double precision,
    PRIMARY KEY (run_id, query_id, rank)
);

CREATE INDEX IF NOT EXISTS idx_{schema}_documents_title
    ON {schema}.documents (ordinance_title);

CREATE INDEX IF NOT EXISTS idx_{schema}_articles_document_article
    ON {schema}.articles (document_id, article_no);

CREATE INDEX IF NOT EXISTS idx_{schema}_paragraphs_article_order
    ON {schema}.paragraphs (article_id, paragraph_order);

CREATE INDEX IF NOT EXISTS idx_{schema}_chunks_document_article
    ON {schema}.chunks (document_id, article_id, paragraph_id);

CREATE INDEX IF NOT EXISTS idx_{schema}_chunks_search_vector
    ON {schema}.chunks USING GIN (search_vector);

CREATE INDEX IF NOT EXISTS idx_{schema}_retrieval_results_run_query_rank
    ON {schema}.retrieval_results (run_id, query_id, rank);
""".strip()

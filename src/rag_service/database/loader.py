from datetime import datetime
import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from psycopg import Connection

from rag_service.database.settings import PostgresSettings
from rag_service.retrieval.query_normalization import LinderaKoNounQueryNormalizer


class OrdinanceArticlesLoader:
    def __init__(self, settings: PostgresSettings) -> None:
        self.settings = settings
        self.schema = settings.schema_name
        dictionary_path = os.environ.get("RAG_LINDERA_KO_DIC_PATH")
        self.term_normalizer = LinderaKoNounQueryNormalizer(
            dictionary_path=Path(dictionary_path) if dictionary_path else None,
        )

    def load_source_records(self, connection: Connection, manifest_dir: Path) -> dict[str, int]:
        inserted = 0
        for manifest_name in ("listing_manifest.jsonl", "detail_manifest.jsonl"):
            path = manifest_dir / manifest_name
            if not path.exists():
                continue
            for row in self._read_jsonl(path):
                source_record_id = row["local_path"]
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        INSERT INTO {self.schema}.source_records (
                            source_record_id, kind, source_url, local_path, sha256, fetched_at, metadata
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (source_record_id) DO UPDATE SET
                            sha256 = EXCLUDED.sha256,
                            fetched_at = EXCLUDED.fetched_at,
                            metadata = EXCLUDED.metadata
                        """,
                        (
                            source_record_id,
                            row["kind"],
                            row["source_url"],
                            row["local_path"],
                            row["sha256"],
                            row["fetched_at"],
                            json.dumps(row.get("metadata", {}), ensure_ascii=False),
                        ),
                    )
                inserted += 1
        return {"source_records": inserted}

    def load_documents(self, connection: Connection, documents_path: Path) -> dict[str, int]:
        documents = 0
        articles = 0

        for document in self._read_jsonl(documents_path):
            document_id = document["document_id"]
            source_uri = document.get("source_uri")
            hist_no = self._extract_hist_no(source_uri)
            detail_source_record_id = (
                f"data/raw/sources/elis/chuncheon/html/{document_id}_{hist_no}.html" if hist_no else None
            )
            metadata = document.get("metadata", {})
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    INSERT INTO {self.schema}.documents (
                        document_id, ordinance_title, source_uri, detail_source_record_id,
                        effective_date, department, phone, enactment_line, metadata
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (document_id) DO UPDATE SET
                        ordinance_title = EXCLUDED.ordinance_title,
                        source_uri = EXCLUDED.source_uri,
                        detail_source_record_id = EXCLUDED.detail_source_record_id,
                        effective_date = EXCLUDED.effective_date,
                        department = EXCLUDED.department,
                        phone = EXCLUDED.phone,
                        enactment_line = EXCLUDED.enactment_line,
                        metadata = EXCLUDED.metadata,
                        updated_at = now()
                    """,
                    (
                        document_id,
                        document["ordinance_title"],
                        source_uri,
                        detail_source_record_id,
                        self._parse_date(metadata.get("effective_date")),
                        metadata.get("department"),
                        metadata.get("phone"),
                        metadata.get("enactment_line"),
                        json.dumps(metadata, ensure_ascii=False),
                    ),
                )
                for article_order, article in enumerate(document.get("articles", []), start=1):
                    article_id = f"{document_id}::{article['article_no']}"
                    article_title = article.get("article_title", "")
                    content = self._build_article_content(article)
                    metadata = article.get("metadata", {})
                    cursor.execute(
                        f"""
                        INSERT INTO {self.schema}.articles AS target (
                            article_id, document_id, article_no, article_title, article_order, content,
                            is_supplementary, metadata, ordinance_title_terms, article_title_terms, content_terms
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (article_id) DO UPDATE SET
                            article_title = EXCLUDED.article_title,
                            article_order = EXCLUDED.article_order,
                            content = EXCLUDED.content,
                            is_supplementary = EXCLUDED.is_supplementary,
                            metadata = EXCLUDED.metadata,
                            ordinance_title_terms = EXCLUDED.ordinance_title_terms,
                            article_title_terms = EXCLUDED.article_title_terms,
                            content_terms = EXCLUDED.content_terms,
                            embedding = CASE
                                WHEN target.content IS DISTINCT FROM EXCLUDED.content THEN NULL
                                ELSE target.embedding
                            END,
                            embedding_model = CASE
                                WHEN target.content IS DISTINCT FROM EXCLUDED.content THEN NULL
                                ELSE target.embedding_model
                            END,
                            embedded_at = CASE
                                WHEN target.content IS DISTINCT FROM EXCLUDED.content THEN NULL
                                ELSE target.embedded_at
                            END,
                            updated_at = now()
                        """,
                        (
                            article_id,
                            document_id,
                            article["article_no"],
                            article_title,
                            article_order,
                            content,
                            article["article_no"].startswith("부칙"),
                            json.dumps(metadata, ensure_ascii=False),
                            self.term_normalizer.normalize_document_text(document["ordinance_title"]),
                            self.term_normalizer.normalize_document_text(article_title),
                            self.term_normalizer.normalize_document_text(content),
                        ),
                    )
                    articles += 1
            documents += 1
        return {
            "documents": documents,
            "articles": articles,
        }

    def refresh_article_search_terms(self, connection: Connection) -> dict[str, int]:
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT
                    articles.article_id,
                    documents.ordinance_title,
                    articles.article_title,
                    articles.content
                FROM {self.schema}.articles
                JOIN {self.schema}.documents
                    ON documents.document_id = articles.document_id
                ORDER BY articles.article_id
                """
            )
            rows = list(cursor.fetchall())

        refreshed = 0
        for row in rows:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    UPDATE {self.schema}.articles
                    SET ordinance_title_terms = %s,
                        article_title_terms = %s,
                        content_terms = %s
                    WHERE article_id = %s
                    """,
                    (
                        self.term_normalizer.normalize_document_text(row["ordinance_title"]),
                        self.term_normalizer.normalize_document_text(row.get("article_title") or ""),
                        self.term_normalizer.normalize_document_text(row["content"]),
                        row["article_id"],
                    ),
                )
            refreshed += 1
        return {"article_terms_refreshed": refreshed}

    def _build_article_content(self, article: dict[str, Any]) -> str:
        paragraph_texts = [
            paragraph["text"].strip()
            for paragraph in article.get("paragraphs", [])
            if paragraph.get("text", "").strip()
        ]
        if paragraph_texts:
            return "\n".join(paragraph_texts)
        return article.get("article_title", "")

    def _read_jsonl(self, path: Path) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                line = line.strip()
                if not line:
                    continue
                rows.append(json.loads(line))
        return rows

    def _parse_date(self, value: str | None):
        if not value:
            return None
        return datetime.strptime(value, "%Y.%m.%d").date()

    def _extract_hist_no(self, source_uri: str | None) -> str | None:
        if not source_uri:
            return None
        return parse_qs(urlparse(source_uri).query).get("histNo", [None])[0]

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
        paragraphs = 0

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
                    cursor.execute(
                        f"""
                        INSERT INTO {self.schema}.articles (
                            article_id, document_id, article_no, article_title, article_order,
                            is_supplementary, metadata
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (article_id) DO UPDATE SET
                            article_title = EXCLUDED.article_title,
                            article_order = EXCLUDED.article_order,
                            is_supplementary = EXCLUDED.is_supplementary,
                            metadata = EXCLUDED.metadata
                        """,
                        (
                            article_id,
                            document_id,
                            article["article_no"],
                            article.get("article_title", ""),
                            article_order,
                            article["article_no"].startswith("부칙"),
                            json.dumps(article.get("metadata", {}), ensure_ascii=False),
                        ),
                    )
                    articles += 1

                    for paragraph_order, paragraph in enumerate(article.get("paragraphs", []), start=1):
                        paragraph_id = f"{article_id}::{paragraph['paragraph_no']}"
                        cursor.execute(
                            f"""
                            INSERT INTO {self.schema}.paragraphs (
                                paragraph_id, article_id, document_id, paragraph_no, paragraph_order, content, metadata
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                            ON CONFLICT (paragraph_id) DO UPDATE SET
                                paragraph_order = EXCLUDED.paragraph_order,
                                content = EXCLUDED.content,
                                metadata = EXCLUDED.metadata
                            """,
                            (
                                paragraph_id,
                                article_id,
                                document_id,
                                paragraph["paragraph_no"],
                                paragraph_order,
                                paragraph["text"],
                                json.dumps(paragraph.get("metadata", {}), ensure_ascii=False),
                            ),
                        )
                        paragraphs += 1
            documents += 1
        return {
            "documents": documents,
            "articles": articles,
            "paragraphs": paragraphs,
        }

    def load_chunks(self, connection: Connection, chunks_path: Path) -> dict[str, int]:
        chunks = 0
        for chunk in self._read_jsonl(chunks_path):
            article_id = f"{chunk['document_id']}::{chunk['article_no']}" if chunk.get("article_no") else None
            paragraph_no = chunk.get("paragraph_no")
            paragraph_id = f"{article_id}::{paragraph_no}" if article_id and paragraph_no else None
            chunk_type = self._infer_chunk_type(article_no=chunk.get("article_no"), paragraph_no=paragraph_no)
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    INSERT INTO {self.schema}.chunks (
                        chunk_id, document_id, article_id, paragraph_id, chunk_type,
                        ordinance_title, article_no, article_title, paragraph_no, content, metadata,
                        ordinance_title_terms, article_title_terms, content_terms
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (chunk_id) DO UPDATE SET
                        article_id = EXCLUDED.article_id,
                        paragraph_id = EXCLUDED.paragraph_id,
                        chunk_type = EXCLUDED.chunk_type,
                        ordinance_title = EXCLUDED.ordinance_title,
                        article_no = EXCLUDED.article_no,
                        article_title = EXCLUDED.article_title,
                        paragraph_no = EXCLUDED.paragraph_no,
                        content = EXCLUDED.content,
                        metadata = EXCLUDED.metadata,
                        ordinance_title_terms = EXCLUDED.ordinance_title_terms,
                        article_title_terms = EXCLUDED.article_title_terms,
                        content_terms = EXCLUDED.content_terms
                    """,
                    (
                        chunk["chunk_id"],
                        chunk["document_id"],
                        article_id,
                        paragraph_id,
                        chunk_type,
                        chunk["ordinance_title"],
                        chunk.get("article_no"),
                        chunk.get("article_title"),
                        paragraph_no,
                        chunk["content"],
                        json.dumps(chunk.get("metadata", {}), ensure_ascii=False),
                        self.term_normalizer.normalize_document_text(chunk["ordinance_title"]),
                        self.term_normalizer.normalize_document_text(chunk.get("article_title") or ""),
                        self.term_normalizer.normalize_document_text(chunk["content"]),
                    ),
                )
            chunks += 1
        return {"chunks": chunks}

    def refresh_chunk_search_terms(self, connection: Connection) -> dict[str, int]:
        with connection.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT chunk_id, ordinance_title, article_title, content
                FROM {self.schema}.chunks
                ORDER BY chunk_id
                """
            )
            rows = list(cursor.fetchall())

        refreshed = 0
        for row in rows:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    UPDATE {self.schema}.chunks
                    SET ordinance_title_terms = %s,
                        article_title_terms = %s,
                        content_terms = %s
                    WHERE chunk_id = %s
                    """,
                    (
                        self.term_normalizer.normalize_document_text(row["ordinance_title"]),
                        self.term_normalizer.normalize_document_text(row.get("article_title") or ""),
                        self.term_normalizer.normalize_document_text(row["content"]),
                        row["chunk_id"],
                    ),
                )
            refreshed += 1
        return {"chunk_terms_refreshed": refreshed}

    def load_qa_examples(self, connection: Connection, qa_path: Path | None) -> dict[str, int]:
        if qa_path is None or not qa_path.exists():
            return {"qa_examples": 0, "qa_chunk_links": 0}

        examples = 0
        links = 0
        for row in self._read_jsonl(qa_path):
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    INSERT INTO {self.schema}.qa_examples (query_id, question, reference_answer, metadata)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (query_id) DO UPDATE SET
                        question = EXCLUDED.question,
                        reference_answer = EXCLUDED.reference_answer,
                        metadata = EXCLUDED.metadata
                    """,
                    (
                        row["query_id"],
                        row["question"],
                        row.get("reference_answer"),
                        json.dumps(row.get("metadata", {}), ensure_ascii=False),
                    ),
                )
                for chunk_id in row.get("relevant_chunk_ids", []):
                    cursor.execute(
                        f"""
                        INSERT INTO {self.schema}.qa_example_chunks (query_id, chunk_id)
                        VALUES (%s, %s)
                        ON CONFLICT (query_id, chunk_id) DO NOTHING
                        """,
                        (row["query_id"], chunk_id),
                    )
                    links += 1
            examples += 1
        return {"qa_examples": examples, "qa_chunk_links": links}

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

    def _infer_chunk_type(self, article_no: str | None, paragraph_no: str | None) -> str:
        if article_no and article_no.startswith("부칙"):
            return "supplementary"
        if paragraph_no is None:
            return "article"
        return "paragraph"

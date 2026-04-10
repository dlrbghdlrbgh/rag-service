from pathlib import Path

from rag_service.database.client import PostgresClient
from rag_service.database.loader import OrdinanceArticlesLoader
from rag_service.database.schema import build_schema_ddl
from rag_service.database.settings import PostgresSettings
from rag_service.retrieval.interfaces import SearchPlan


class DatabaseService:
    def __init__(self, settings: PostgresSettings) -> None:
        self.settings = settings
        self.client = PostgresClient(settings)
        self.loader = OrdinanceArticlesLoader(settings)

    def initialize_schema(self) -> None:
        ddl = build_schema_ddl(self.settings)
        with self.client.connect() as connection, connection.cursor() as cursor:
            cursor.execute(ddl)
            connection.commit()

    def load_elis_chuncheon(
        self,
        manifest_dir: Path,
        documents_path: Path,
        chunks_path: Path,
        qa_path: Path | None = None,
    ) -> dict[str, int]:
        with self.client.connect() as connection:
            summary = {}
            summary.update(self.loader.load_source_records(connection, manifest_dir))
            summary.update(self.loader.load_documents(connection, documents_path))
            summary.update(self.loader.load_chunks(connection, chunks_path))
            summary.update(self.loader.load_qa_examples(connection, qa_path))
            connection.commit()
        return summary

    def execute_search_plan(self, plan: SearchPlan) -> list[dict]:
        with self.client.connect() as connection, connection.cursor() as cursor:
            cursor.execute(plan.sql, plan.params)
            return list(cursor.fetchall())

    def refresh_chunk_search_terms(self) -> dict[str, int]:
        with self.client.connect() as connection:
            summary = self.loader.refresh_chunk_search_terms(connection)
            connection.commit()
        return summary

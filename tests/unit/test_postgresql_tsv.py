import unittest

from rag_service.database.schema import build_schema_ddl
from rag_service.database.settings import PostgresSettings
from rag_service.retrieval.interfaces import SearchRequest
from rag_service.retrieval.lexical.postgresql_tsv import PostgresTSVectorLexicalAdapter


class PostgresSchemaTest(unittest.TestCase):
    def test_build_schema_ddl_includes_schema_name(self) -> None:
        ddl = build_schema_ddl(PostgresSettings(dsn="postgresql://example", schema_name="ordinance_articles"))
        self.assertIn("CREATE SCHEMA IF NOT EXISTS ordinance_articles", ddl)
        self.assertIn("CREATE TABLE IF NOT EXISTS ordinance_articles.documents", ddl)
        self.assertIn("CREATE TABLE IF NOT EXISTS ordinance_articles.articles", ddl)
        self.assertIn("embedding vector", ddl)
        self.assertIn(
            "COMMENT ON COLUMN ordinance_articles.articles.search_vector IS",
            ddl,
        )
        self.assertNotIn("CREATE TABLE IF NOT EXISTS ordinance_articles.paragraphs", ddl)
        self.assertNotIn("CREATE TABLE IF NOT EXISTS ordinance_articles.chunks", ddl)

    def test_search_adapter_uses_schema_qualified_table(self) -> None:
        adapter = PostgresTSVectorLexicalAdapter(schema_name="ordinance_articles")
        plan = adapter.build_plan(SearchRequest(query="춘천시 조례", limit=3))
        self.assertIn("SELECT articles.article_id", plan.sql)
        self.assertIn("FROM ordinance_articles.articles", plan.sql)
        self.assertIn("JOIN ordinance_articles.documents", plan.sql)
        self.assertEqual(plan.metadata["schema_name"], "ordinance_articles")

    def test_search_adapter_defaults_to_articles_table(self) -> None:
        adapter = PostgresTSVectorLexicalAdapter()
        self.assertEqual(adapter.table_name, "articles")
        self.assertEqual(adapter.query_parser, "plainto_tsquery")
        self.assertEqual(adapter.rank_function, "ts_rank_cd")


if __name__ == "__main__":
    unittest.main()

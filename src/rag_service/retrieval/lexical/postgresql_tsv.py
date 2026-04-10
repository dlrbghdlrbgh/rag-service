from dataclasses import asdict, dataclass

from rag_service.retrieval.interfaces import LexicalSearchAdapter, SearchPlan, SearchRequest


ALLOWED_QUERY_PARSERS = {"plainto_tsquery", "websearch_to_tsquery"}
ALLOWED_RANK_FUNCTIONS = {"ts_rank", "ts_rank_cd"}


@dataclass(slots=True)
class PostgresTSVectorLexicalAdapter(LexicalSearchAdapter):
    schema_name: str = "ordinance_articles"
    table_name: str = "chunks"
    vector_column: str = "search_vector"
    content_column: str = "content"
    query_parser: str = "plainto_tsquery"
    rank_function: str = "ts_rank_cd"
    config: str = "simple"

    def __post_init__(self) -> None:
        if self.query_parser not in ALLOWED_QUERY_PARSERS:
            raise ValueError(f"Unsupported query parser: {self.query_parser}")
        if self.rank_function not in ALLOWED_RANK_FUNCTIONS:
            raise ValueError(f"Unsupported rank function: {self.rank_function}")

    def build_plan(self, request: SearchRequest) -> SearchPlan:
        qualified_table = f"{self.schema_name}.{self.table_name}" if self.schema_name else self.table_name
        query_sql = f"{self.query_parser}(%s, %s)"
        rank_sql = f"{self.rank_function}({self.vector_column}, {query_sql})"
        sql = (
            f"SELECT chunk_id, document_id, ordinance_title, article_no, paragraph_no, "
            f"{self.content_column}, {rank_sql} AS score "
            f"FROM {qualified_table} "
            f"WHERE {self.vector_column} @@ {query_sql} "
            f"ORDER BY score DESC, chunk_id ASC "
            f"LIMIT %s;"
        )
        params = [self.config, request.query, self.config, request.query, request.limit]
        return SearchPlan(
            engine="postgresql-tsvector",
            query=request.query,
            sql=sql,
            params=params,
            metadata={
                "schema_name": self.schema_name,
                "table_name": self.table_name,
                "query_parser": self.query_parser,
                "rank_function": self.rank_function,
                "config": self.config,
                **request.metadata,
            },
        )

    def build_index_ddl(self) -> str:
        qualified_table = f"{self.schema_name}.{self.table_name}" if self.schema_name else self.table_name
        index_prefix = f"{self.schema_name}_{self.table_name}" if self.schema_name else self.table_name
        return "\n".join(
            [
                f"ALTER TABLE {qualified_table}",
                "ADD COLUMN IF NOT EXISTS ordinance_title_terms text NOT NULL DEFAULT '';",
                f"ALTER TABLE {qualified_table}",
                "ADD COLUMN IF NOT EXISTS article_title_terms text NOT NULL DEFAULT '';",
                f"ALTER TABLE {qualified_table}",
                "ADD COLUMN IF NOT EXISTS content_terms text NOT NULL DEFAULT '';",
                "",
                f"DROP INDEX IF EXISTS idx_{index_prefix}_{self.vector_column};",
                f"ALTER TABLE {qualified_table} DROP COLUMN IF EXISTS {self.vector_column};",
                f"ALTER TABLE {qualified_table}",
                f"ADD COLUMN IF NOT EXISTS {self.vector_column} tsvector GENERATED ALWAYS AS (",
                f"    setweight(to_tsvector('{self.config}', coalesce(ordinance_title_terms, '')), 'A') ||",
                f"    setweight(to_tsvector('{self.config}', coalesce(article_title_terms, '')), 'B') ||",
                f"    setweight(to_tsvector('{self.config}', coalesce(content_terms, '')), 'C')",
                ") STORED;",
                "",
                f"CREATE INDEX IF NOT EXISTS idx_{index_prefix}_{self.vector_column}",
                f"ON {qualified_table} USING GIN ({self.vector_column});",
            ]
        )

    def describe(self) -> dict[str, str]:
        return asdict(self)

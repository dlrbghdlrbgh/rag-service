from typing import Any

from rag_service.retrieval.interfaces import LexicalSearchAdapter, SearchRequest


class SearchService:
    def __init__(self, lexical_adapter: LexicalSearchAdapter) -> None:
        self.lexical_adapter = lexical_adapter

    def create_lexical_plan(
        self,
        query: str,
        limit: int = 5,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, object]:
        request = SearchRequest(query=query, limit=limit, metadata=metadata or {})
        plan = self.lexical_adapter.build_plan(request)
        return {
            "engine": plan.engine,
            "query": plan.query,
            "sql": plan.sql,
            "params": plan.params,
            "metadata": plan.metadata,
        }

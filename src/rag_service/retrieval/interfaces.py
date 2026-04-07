from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class SearchRequest:
    query: str
    limit: int = 5
    filters: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class SearchPlan:
    engine: str
    query: str
    sql: str
    params: list[Any]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class NormalizedQuery:
    raw_query: str
    normalized_query: str
    tokens: list[str] = field(default_factory=list)
    normalizer_name: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)


class LexicalSearchAdapter(ABC):
    @abstractmethod
    def build_plan(self, request: SearchRequest) -> SearchPlan:
        raise NotImplementedError


class QueryNormalizer(ABC):
    @abstractmethod
    def normalize(self, raw_query: str) -> NormalizedQuery:
        raise NotImplementedError


class DenseSearchAdapter(ABC):
    @abstractmethod
    def describe(self) -> dict[str, Any]:
        raise NotImplementedError


class HybridSearchAdapter(ABC):
    @abstractmethod
    def describe(self) -> dict[str, Any]:
        raise NotImplementedError


class Reranker(ABC):
    @abstractmethod
    def describe(self) -> dict[str, Any]:
        raise NotImplementedError

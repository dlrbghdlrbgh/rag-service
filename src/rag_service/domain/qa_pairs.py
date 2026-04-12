from dataclasses import dataclass, field


@dataclass(slots=True)
class QuestionAnswerExample:
    query_id: str
    question: str
    relevant_article_ids: list[str]
    reference_answer: str | None = None


@dataclass(slots=True)
class RetrievalRecord:
    query_id: str
    retrieved_article_ids: list[str] = field(default_factory=list)
    raw_query: str | None = None
    normalized_query: str | None = None
    tokens: list[str] = field(default_factory=list)
    normalizer_name: str | None = None


@dataclass(slots=True)
class QueryEvaluation:
    query_id: str
    precision_at_k: float
    recall_at_k: float
    reciprocal_rank: float

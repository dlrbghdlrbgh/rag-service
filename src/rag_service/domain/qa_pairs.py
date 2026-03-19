from dataclasses import dataclass, field


@dataclass(slots=True)
class QuestionAnswerExample:
    query_id: str
    question: str
    relevant_chunk_ids: list[str]
    reference_answer: str | None = None


@dataclass(slots=True)
class RetrievalRecord:
    query_id: str
    retrieved_chunk_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class QueryEvaluation:
    query_id: str
    precision_at_k: float
    recall_at_k: float
    reciprocal_rank: float

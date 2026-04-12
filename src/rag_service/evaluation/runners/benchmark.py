from dataclasses import asdict

from rag_service.domain.qa_pairs import QueryEvaluation, QuestionAnswerExample, RetrievalRecord
from rag_service.evaluation.metrics.retrieval import precision_at_k, recall_at_k, reciprocal_rank


class BenchmarkRunner:
    def __init__(self, k: int = 5) -> None:
        self.k = k

    def evaluate(
        self,
        examples: list[QuestionAnswerExample],
        retrieval_records: list[RetrievalRecord],
    ) -> dict[str, object]:
        records_by_query = {record.query_id: record for record in retrieval_records}
        evaluations: list[QueryEvaluation] = []

        for example in examples:
            retrieval = records_by_query.get(example.query_id, RetrievalRecord(query_id=example.query_id))
            relevant = set(example.relevant_article_ids)
            evaluations.append(
                QueryEvaluation(
                    query_id=example.query_id,
                    precision_at_k=precision_at_k(retrieval.retrieved_article_ids, relevant, self.k),
                    recall_at_k=recall_at_k(retrieval.retrieved_article_ids, relevant, self.k),
                    reciprocal_rank=reciprocal_rank(retrieval.retrieved_article_ids, relevant),
                )
            )

        size = len(evaluations) or 1
        return {
            "k": self.k,
            "query_count": len(evaluations),
            "average_precision_at_k": sum(item.precision_at_k for item in evaluations) / size,
            "average_recall_at_k": sum(item.recall_at_k for item in evaluations) / size,
            "average_mrr": sum(item.reciprocal_rank for item in evaluations) / size,
            "details": [asdict(item) for item in evaluations],
        }

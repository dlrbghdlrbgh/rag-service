from rag_service.domain.qa_pairs import QuestionAnswerExample, RetrievalRecord
from rag_service.evaluation.runners.benchmark import BenchmarkRunner


class ExperimentService:
    def evaluate_retrieval(
        self,
        examples: list[QuestionAnswerExample],
        retrieval_records: list[RetrievalRecord],
        k: int = 5,
    ) -> dict[str, object]:
        runner = BenchmarkRunner(k=k)
        return runner.evaluate(examples=examples, retrieval_records=retrieval_records)

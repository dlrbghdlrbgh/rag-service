import unittest

from rag_service.evaluation.metrics.retrieval import precision_at_k, recall_at_k, reciprocal_rank


class RetrievalMetricsTest(unittest.TestCase):
    def test_precision_at_k_counts_hits_in_top_k(self) -> None:
        score = precision_at_k(["a", "b", "c"], {"b", "z"}, 2)
        self.assertEqual(score, 0.5)

    def test_recall_at_k_uses_relevant_set_size(self) -> None:
        score = recall_at_k(["a", "b", "c"], {"b", "c", "z"}, 3)
        self.assertAlmostEqual(score, 2 / 3)

    def test_reciprocal_rank_uses_first_hit(self) -> None:
        score = reciprocal_rank(["a", "x", "b"], {"b"})
        self.assertAlmostEqual(score, 1 / 3)


if __name__ == "__main__":
    unittest.main()

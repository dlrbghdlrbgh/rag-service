import unittest
from pathlib import Path

from rag_service.retrieval.query_normalization import LinderaKoNounQueryNormalizer


class FakeToken:
    def __init__(self, surface: str, pos: str, byte_start: int, byte_end: int) -> None:
        self.surface = surface
        self.details = [pos]
        self.byte_start = byte_start
        self.byte_end = byte_end


class FakeTokenizer:
    def __init__(self, tokens: list[FakeToken]) -> None:
        self._tokens = tokens

    def tokenize(self, query: str) -> list[FakeToken]:
        return self._tokens


class QueryNormalizationTest(unittest.TestCase):
    def test_lindera_normalizer_keeps_compound_nouns(self) -> None:
        tokens = [
            FakeToken("양육비", "NNG", 0, 9),
            FakeToken("이행", "NNG", 10, 16),
            FakeToken("확보", "NNG", 16, 22),
            FakeToken("지원", "NNG", 23, 29),
            FakeToken("대상", "NNG", 29, 35),
            FakeToken("은", "JX", 35, 38),
            FakeToken("누구", "NP", 39, 45),
            FakeToken("인가", "VCP+EC", 45, 51),
        ]
        normalizer = LinderaKoNounQueryNormalizer()
        normalizer._tokenizer = FakeTokenizer(tokens)

        normalized = normalizer.normalize("양육비 이행확보 지원대상은 누구인가")

        self.assertEqual(normalized.normalized_query, "양육비 이행확보 지원대상")
        self.assertEqual(normalized.tokens, ["양육비", "이행확보", "지원대상"])
        self.assertEqual(normalized.normalizer_name, "lindera-ko-noun")

    def test_lindera_normalizer_dedupes_tokens(self) -> None:
        tokens = [
            FakeToken("사회", "NNG", 0, 6),
            FakeToken("적", "XSN", 6, 9),
            FakeToken("경제", "NNG", 9, 15),
            FakeToken("는", "JX", 15, 18),
            FakeToken("사회", "NNG", 19, 25),
            FakeToken("적", "XSN", 25, 28),
            FakeToken("경제", "NNG", 28, 34),
        ]
        normalizer = LinderaKoNounQueryNormalizer()
        normalizer._tokenizer = FakeTokenizer(tokens)

        normalized = normalizer.normalize("사회적경제는 사회적경제")

        self.assertEqual(normalized.tokens, ["사회적경제"])

    def test_rule_based_fallback_removes_suffixes(self) -> None:
        normalizer = LinderaKoNounQueryNormalizer(dictionary_path=Path("/nonexistent/lindera-ko-dic"))

        normalized = normalizer.normalize("춘천시 양육비 이행확보 지원 조례에서 지원대상은 누구인가?")

        self.assertEqual(normalized.normalizer_name, "rule-based-fallback")
        self.assertEqual(normalized.tokens, ["양육비", "이행확보", "지원대상"])

    def test_raw_fallback_avoids_empty_result(self) -> None:
        normalizer = LinderaKoNounQueryNormalizer()

        normalized = normalizer.normalize("!?")

        self.assertEqual(normalized.normalizer_name, "lindera-ko-noun-fallback")
        self.assertEqual(normalized.normalized_query, "")
        self.assertEqual(normalized.tokens, [])

    def test_definition_query_prefers_primary_concept(self) -> None:
        tokens = [
            FakeToken("사회", "NNG", 0, 6),
            FakeToken("적", "XSN", 6, 9),
            FakeToken("경제", "NNG", 9, 15),
            FakeToken("는", "JX", 15, 18),
            FakeToken("무엇", "NP", 19, 25),
            FakeToken("을", "JKO", 25, 28),
            FakeToken("뜻", "NNG", 29, 32),
            FakeToken("하", "XSV", 32, 35),
            FakeToken("는가", "EC", 35, 41),
        ]
        normalizer = LinderaKoNounQueryNormalizer()
        normalizer._tokenizer = FakeTokenizer(tokens)

        normalized = normalizer.normalize("사회적경제는 무엇을 뜻하는가")

        self.assertEqual(normalized.tokens, ["사회적경제"])


if __name__ == "__main__":
    unittest.main()

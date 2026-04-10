from __future__ import annotations

from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import unicodedata
from typing import Any

from rag_service.retrieval.interfaces import NormalizedQuery, QueryNormalizer

try:
    from lindera import TokenizerBuilder
except ImportError:  # pragma: no cover - covered by fallback behavior
    TokenizerBuilder = None


NON_TEXT_PATTERN = re.compile(r"[^0-9A-Za-z가-힣\s]")
WHITESPACE_PATTERN = re.compile(r"\s+")

FALLBACK_SUFFIXES = (
    "무엇인가",
    "누구인가",
    "어떻게",
    "입니까",
    "인가요",
    "되는가",
    "할수있는가",
    "할수있는",
    "수있는가",
    "수있는",
    "에서",
    "에는",
    "으로",
    "에게",
    "대한",
    "관련",
    "조례의",
    "조례에서",
    "인가",
    "은",
    "는",
    "이",
    "가",
    "을",
    "를",
    "의",
    "와",
    "과",
    "도",
    "만",
)
QUESTION_STOPWORDS = {
    "무엇",
    "누구",
    "뜻",
    "내용",
    "범위",
    "관련",
    "대한",
    "대해",
    "조례",
    "춘천시",
    "지원",
    "포함",
    "수행",
    "마련",
    "하나",
    "증진",
}
ALLOWED_NOUN_PREFIXES = ("NN", "NR", "SL", "SN")
COMPOUND_GLUE_POS = {"XSN", "XPN"}
EXCLUDED_POS = {"NP"}


def build_query_normalizer_from_env() -> QueryNormalizer:
    dictionary_path = os.environ.get("RAG_LINDERA_KO_DIC_PATH")
    return LinderaKoNounQueryNormalizer(
        dictionary_path=Path(dictionary_path) if dictionary_path else None,
    )


@dataclass(slots=True)
class LinderaKoNounQueryNormalizer(QueryNormalizer):
    dictionary_path: Path | None = None
    max_tokens: int = 6
    _tokenizer: Any | None = field(default=None, init=False, repr=False)
    _tokenizer_unavailable_reason: str | None = field(default=None, init=False, repr=False)

    def normalize(self, raw_query: str) -> NormalizedQuery:
        cleaned_query = self._clean_query(raw_query)
        if not cleaned_query:
            return NormalizedQuery(
                raw_query=raw_query,
                normalized_query="",
                tokens=[],
                normalizer_name="lindera-ko-noun-fallback",
            )

        lindera_tokens = self._tokenize_with_lindera(cleaned_query)
        if lindera_tokens:
            lindera_tokens = self._post_process_tokens(
                lindera_tokens,
                stopwords=QUESTION_STOPWORDS,
                max_tokens=self.max_tokens,
                prune_subtokens=True,
            )
        if "뜻" in cleaned_query and lindera_tokens:
            lindera_tokens = lindera_tokens[:1]
        if lindera_tokens:
            return NormalizedQuery(
                raw_query=raw_query,
                normalized_query=" ".join(lindera_tokens),
                tokens=lindera_tokens,
                normalizer_name="lindera-ko-noun",
            )

        fallback_tokens = self._fallback_tokens(
            cleaned_query,
            stopwords=QUESTION_STOPWORDS,
            max_tokens=self.max_tokens,
            prune_subtokens=True,
            strip_suffixes=True,
        )
        if "뜻" in cleaned_query and fallback_tokens:
            fallback_tokens = fallback_tokens[:1]
        if fallback_tokens:
            return NormalizedQuery(
                raw_query=raw_query,
                normalized_query=" ".join(fallback_tokens),
                tokens=fallback_tokens,
                normalizer_name="rule-based-fallback",
                metadata={"fallback_reason": self._tokenizer_unavailable_reason},
            )

        final_token = cleaned_query.replace(" ", "")
        return NormalizedQuery(
            raw_query=raw_query,
            normalized_query=final_token,
            tokens=[final_token] if len(final_token) > 1 else [],
            normalizer_name="query-raw-fallback",
            metadata={"fallback_reason": self._tokenizer_unavailable_reason},
        )

    def normalize_document_text(self, text: str) -> str:
        return " ".join(
            self._extract_terms(
                text,
                stopwords=None,
                max_tokens=None,
                prune_subtokens=False,
                strip_suffixes=False,
            )
        )

    def _tokenize_with_lindera(self, query: str) -> list[str]:
        tokenizer = self._get_tokenizer()
        if tokenizer is None:
            return []

        encoded_query = query.encode("utf-8")
        tokens: list[str] = []
        compound_parts: list[str] = []
        previous_end: int | None = None

        def flush_compound() -> None:
            nonlocal compound_parts
            if not compound_parts:
                return
            tokens.append("".join(compound_parts))
            compound_parts = []

        for token in tokenizer.tokenize(query):
            detail = token.details[0] if token.details else ""
            surface = WHITESPACE_PATTERN.sub("", token.surface)

            if detail in COMPOUND_GLUE_POS and compound_parts:
                compound_parts.append(surface)
                previous_end = token.byte_end
                continue

            if self._is_allowed_noun(detail):
                has_gap = False
                if previous_end is not None and compound_parts:
                    gap = encoded_query[previous_end:token.byte_start].decode("utf-8", errors="ignore")
                    has_gap = bool(gap)
                if has_gap:
                    flush_compound()
                compound_parts.append(surface)
                previous_end = token.byte_end
                continue

            flush_compound()
            previous_end = token.byte_end

        flush_compound()
        return tokens

    def _extract_terms(
        self,
        text: str,
        stopwords: set[str] | None,
        max_tokens: int | None,
        prune_subtokens: bool,
        strip_suffixes: bool,
    ) -> list[str]:
        cleaned_text = self._clean_query(text)
        if not cleaned_text:
            return []
        lindera_tokens = self._tokenize_with_lindera(cleaned_text)
        if lindera_tokens:
            return self._post_process_tokens(
                lindera_tokens,
                stopwords=stopwords,
                max_tokens=max_tokens,
                prune_subtokens=prune_subtokens,
            )
        return self._fallback_tokens(
            cleaned_text,
            stopwords=stopwords,
            max_tokens=max_tokens,
            prune_subtokens=prune_subtokens,
            strip_suffixes=strip_suffixes,
        )

    def _fallback_tokens(
        self,
        query: str,
        stopwords: set[str] | None,
        max_tokens: int | None,
        prune_subtokens: bool,
        strip_suffixes: bool,
    ) -> list[str]:
        tokens: list[str] = []
        normalized_query = WHITESPACE_PATTERN.sub(" ", NON_TEXT_PATTERN.sub(" ", query)).strip()
        for raw_token in normalized_query.split():
            candidate = self._strip_suffixes(raw_token) if strip_suffixes else raw_token
            if self._is_valid_token(candidate, stopwords=stopwords):
                tokens.append(candidate)
        return self._post_process_tokens(
            tokens,
            stopwords=stopwords,
            max_tokens=max_tokens,
            prune_subtokens=prune_subtokens,
        )

    def _get_tokenizer(self) -> Any | None:
        if self._tokenizer is not None:
            return self._tokenizer
        if TokenizerBuilder is None:
            self._tokenizer_unavailable_reason = "lindera-python not installed"
            return None
        if self.dictionary_path is None:
            self._tokenizer_unavailable_reason = "RAG_LINDERA_KO_DIC_PATH is not set"
            return None
        if not self.dictionary_path.exists():
            self._tokenizer_unavailable_reason = f"Dictionary path does not exist: {self.dictionary_path}"
            return None

        try:
            builder = TokenizerBuilder()
            builder.set_dictionary(str(self.dictionary_path))
            self._tokenizer = builder.build()
        except Exception as exc:  # pragma: no cover - exercised in live env
            self._tokenizer_unavailable_reason = str(exc)
            return None
        return self._tokenizer

    def _is_allowed_noun(self, detail: str) -> bool:
        if detail in EXCLUDED_POS:
            return False
        return detail.startswith(ALLOWED_NOUN_PREFIXES)

    def _strip_suffixes(self, token: str) -> str:
        candidate = token
        for suffix in FALLBACK_SUFFIXES:
            if candidate.endswith(suffix) and len(candidate) > len(suffix) + 1:
                candidate = candidate[: -len(suffix)]
                break
        return candidate

    def _is_valid_token(self, token: str, stopwords: set[str] | None) -> bool:
        token = token.strip()
        if len(token) <= 1:
            return False
        if stopwords and token in stopwords:
            return False
        return True

    def _post_process_tokens(
        self,
        tokens: list[str],
        stopwords: set[str] | None,
        max_tokens: int | None,
        prune_subtokens: bool,
    ) -> list[str]:
        filtered = [token for token in tokens if self._is_valid_token(token, stopwords=stopwords)]
        deduped = self._dedupe_tokens(filtered)
        if prune_subtokens:
            deduped = self._prune_subtokens(deduped)
        if max_tokens is not None:
            return deduped[:max_tokens]
        return deduped

    def _dedupe_tokens(self, tokens: list[str]) -> list[str]:
        seen: set[str] = set()
        deduped: list[str] = []
        for token in tokens:
            if token in seen:
                continue
            seen.add(token)
            deduped.append(token)
        return deduped

    def _prune_subtokens(self, tokens: list[str]) -> list[str]:
        pruned: list[str] = []
        for token in tokens:
            if any(token != other and token in other for other in tokens):
                continue
            pruned.append(token)
        return pruned

    def _clean_query(self, raw_query: str) -> str:
        normalized = unicodedata.normalize("NFKC", raw_query)
        normalized = NON_TEXT_PATTERN.sub(" ", normalized)
        return WHITESPACE_PATTERN.sub(" ", normalized).strip()

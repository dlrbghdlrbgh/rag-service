from dataclasses import dataclass, field
from typing import Any

from rag_service.domain.ordinances import OrdinanceArticle, OrdinanceParagraph


@dataclass(slots=True)
class OrdinanceDocument:
    document_id: str
    ordinance_title: str
    source_uri: str | None = None
    articles: list[OrdinanceArticle] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "OrdinanceDocument":
        articles = [
            OrdinanceArticle(
                article_no=article["article_no"],
                article_title=article.get("article_title", ""),
                paragraphs=[
                    OrdinanceParagraph(
                        paragraph_no=paragraph["paragraph_no"],
                        text=paragraph["text"],
                    )
                    for paragraph in article.get("paragraphs", [])
                ],
            )
            for article in payload.get("articles", [])
        ]
        return cls(
            document_id=payload["document_id"],
            ordinance_title=payload["ordinance_title"],
            source_uri=payload.get("source_uri"),
            articles=articles,
            metadata=payload.get("metadata", {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_id": self.document_id,
            "ordinance_title": self.ordinance_title,
            "source_uri": self.source_uri,
            "articles": [
                {
                    "article_no": article.article_no,
                    "article_title": article.article_title,
                    "paragraphs": [
                        {
                            "paragraph_no": paragraph.paragraph_no,
                            "text": paragraph.text,
                        }
                        for paragraph in article.paragraphs
                    ],
                }
                for article in self.articles
            ],
            "metadata": self.metadata,
        }


@dataclass(slots=True)
class OrdinanceChunk:
    chunk_id: str
    document_id: str
    ordinance_title: str
    article_no: str
    article_title: str
    paragraph_no: str | None
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "ordinance_title": self.ordinance_title,
            "article_no": self.article_no,
            "article_title": self.article_title,
            "paragraph_no": self.paragraph_no,
            "content": self.content,
            "metadata": self.metadata,
        }

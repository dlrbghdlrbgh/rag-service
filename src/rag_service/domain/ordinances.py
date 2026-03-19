from dataclasses import dataclass, field


@dataclass(slots=True)
class OrdinanceParagraph:
    paragraph_no: str
    text: str


@dataclass(slots=True)
class OrdinanceArticle:
    article_no: str
    article_title: str
    paragraphs: list[OrdinanceParagraph] = field(default_factory=list)

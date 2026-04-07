from dataclasses import asdict
import re
from typing import Any
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup, Tag

from rag_service.domain.documents import OrdinanceDocument
from rag_service.domain.ordinances import OrdinanceArticle, OrdinanceParagraph
from rag_service.ingestion.sources.elis.models import ElisListingEntry, ElisListingPage


LISTING_ONCLICK_PATTERN = re.compile(r"fnSrchDtls\('(?P<alr_no>\d+)','(?P<hist_no>\d+)'")
TOTAL_COUNT_PATTERN = re.compile(r"총\s*([\d,]+)\s*건")
ARTICLE_HEADING_PATTERN = re.compile(r"^(제\d+조)(?:\((.+?)\))?$")
EFFECTIVE_DATE_PATTERN = re.compile(r"\[시행\s*([0-9.]+)\]")
MANAGING_DEPARTMENT_PATTERN = re.compile(r"관리책임부서명\s*:\s*(.+?)\s*관리책임전화번호\s*:\s*(.+)")
PARAGRAPH_LABEL_PATTERN = re.compile(r"^(?P<label>[①②③④⑤⑥⑦⑧⑨⑩]|\d+\.|[가-하]\.)\s*")
INLINE_HEADING_PATTERN = re.compile(r"^(?P<heading>부\s*칙|제\d+조(?:\([^)]+\))?)\s*(?P<body>.*)$")


class ElisParser:
    def parse_listing_page(self, html: str, page: int, page_size: int, detail_url_builder) -> ElisListingPage:
        soup = BeautifulSoup(html, "html.parser")
        total_match = None
        for paragraph in soup.find_all("p"):
            total_match = TOTAL_COUNT_PATTERN.search(paragraph.get_text(" ", strip=True))
            if total_match is not None:
                break
        if total_match is None:
            raise ValueError("Failed to parse total count from ELIS listing page.")
        total_count = int(total_match.group(1).replace(",", ""))

        table = soup.find("table", attrs={"summary": re.compile("전체자치법규 목록", re.I)}) or soup.find(
            "caption", string=re.compile("전체자치법규 목록 테이블")
        )
        if table is None:
            table = soup.find("table", string=re.compile("전체자치법규 목록 테이블"))
        results_table = soup.find("caption", string=re.compile("전체자치법규 목록 테이블"))
        tbody = results_table.find_parent("table").find("tbody") if results_table else None
        if tbody is None:
            raise ValueError("Failed to locate results table in ELIS listing page.")

        entries: list[ElisListingEntry] = []
        for row in tbody.find_all("tr", recursive=False):
            cells = row.find_all("td", recursive=False)
            if len(cells) != 6:
                continue
            link = cells[1].find("a")
            if link is None:
                continue
            onclick = link.get("onclick", "")
            match = LISTING_ONCLICK_PATTERN.search(onclick)
            if match is None:
                continue
            title = self._normalize_whitespace(link.get_text(" ", strip=True))
            cell_text = self._normalize_whitespace(cells[1].get_text(" ", strip=True))
            status_marker = self._extract_status_marker(cell_text=cell_text, title=title)
            entries.append(
                ElisListingEntry(
                    alr_no=match.group("alr_no"),
                    hist_no=match.group("hist_no"),
                    title=title,
                    status_marker=status_marker,
                    jurisdiction=self._normalize_whitespace(cells[0].get_text(" ", strip=True)),
                    revision_date=self._normalize_whitespace(cells[2].get_text(" ", strip=True)),
                    document_type=self._normalize_whitespace(cells[3].get_text(" ", strip=True)),
                    revision_kind=self._normalize_whitespace(cells[4].get_text(" ", strip=True)),
                    department=self._normalize_whitespace(cells[5].get_text(" ", strip=True)),
                    detail_url=detail_url_builder(match.group("alr_no"), match.group("hist_no")),
                    page=page,
                )
            )

        return ElisListingPage(page=page, page_size=page_size, total_count=total_count, entries=entries)

    def parse_document(self, html: str, source_url: str) -> OrdinanceDocument:
        soup = BeautifulSoup(html, "html.parser")
        title_node = soup.select_one("#bdtSrch .title-area strong")
        if title_node is None:
            raise ValueError("Failed to parse ordinance title from ELIS detail page.")

        document_id = parse_qs(urlparse(source_url).query).get("alrNo", [""])[0]
        title_area = soup.select_one("#bdtSrch .title-area")
        detail_nodes = title_area.find_all("p", recursive=False) if title_area else []
        enactment_line = self._normalize_whitespace(detail_nodes[0].get_text(" ", strip=True)) if detail_nodes else ""
        department_line = self._normalize_whitespace(detail_nodes[1].get_text(" ", strip=True)) if len(detail_nodes) > 1 else ""
        metadata = self._build_metadata(
            source_url=source_url,
            enactment_line=enactment_line,
            department_line=department_line,
        )

        articles: list[OrdinanceArticle] = []
        supplementary_index = 0
        for block in soup.select("#bdtSrch .cont-area > div.txt"):
            article = self._parse_article_block(block)
            if article is not None:
                if self._is_supplementary_block(block):
                    supplementary_index += 1
                    article = self._normalize_supplementary_article(article, supplementary_index)
                articles.append(article)

        return OrdinanceDocument(
            document_id=document_id,
            ordinance_title=self._normalize_whitespace(title_node.get_text(" ", strip=True)),
            source_uri=source_url,
            articles=articles,
            metadata=metadata,
        )

    def document_to_row(self, document: OrdinanceDocument) -> dict[str, Any]:
        return document.to_dict()

    def listing_to_row(self, listing: ElisListingEntry) -> dict[str, Any]:
        return asdict(listing)

    def _parse_article_block(self, block: Tag) -> OrdinanceArticle | None:
        paragraphs = block.find_all("p", recursive=False)
        if not paragraphs:
            text = self._normalize_whitespace(block.get_text(" ", strip=True))
            if not text:
                return None
            heading_node = block.find("strong", recursive=False)
            heading_text = self._normalize_whitespace(heading_node.get_text(" ", strip=True)) if heading_node else ""
            if not heading_text:
                inline_match = INLINE_HEADING_PATTERN.match(text)
                if inline_match is not None:
                    heading_text = self._normalize_whitespace(inline_match.group("heading"))
                    text = self._normalize_whitespace(inline_match.group("body"))
            article_no, article_title = self._parse_heading(heading_text, fallback_id=block.get("id", ""))
            if heading_text and text.startswith(heading_text):
                text = self._normalize_whitespace(text[len(heading_text) :])
            return OrdinanceArticle(
                article_no=article_no,
                article_title=article_title,
                paragraphs=[OrdinanceParagraph(paragraph_no="main", text=text)] if text else [],
            )

        first_paragraph = paragraphs[0]
        heading_node = first_paragraph.find("strong")
        if heading_node is None:
            heading_node = block.find("strong", recursive=False)
        heading_text = self._normalize_whitespace(heading_node.get_text(" ", strip=True)) if heading_node else ""
        if not heading_text:
            first_line_text = self._normalize_whitespace(first_paragraph.get_text(" ", strip=True))
            inline_match = INLINE_HEADING_PATTERN.match(first_line_text)
            if inline_match is not None:
                heading_text = self._normalize_whitespace(inline_match.group("heading"))
        article_no, article_title = self._parse_heading(heading_text, fallback_id=block.get("id", ""))

        normalized_paragraphs: list[OrdinanceParagraph] = []
        for index, paragraph in enumerate(paragraphs, start=1):
            line_text = self._normalize_whitespace(paragraph.get_text(" ", strip=True))
            if index == 1 and heading_text and line_text.startswith(heading_text):
                line_text = self._normalize_whitespace(line_text[len(heading_text) :])
            if not line_text:
                continue
            normalized_paragraphs.append(
                OrdinanceParagraph(
                    paragraph_no=self._infer_paragraph_no(line_text=line_text, index=index),
                    text=line_text,
                )
            )
        normalized_paragraphs = self._deduplicate_paragraph_numbers(normalized_paragraphs)

        return OrdinanceArticle(
            article_no=article_no,
            article_title=article_title,
            paragraphs=normalized_paragraphs,
        )

    def _normalize_supplementary_article(self, article: OrdinanceArticle, supplementary_index: int) -> OrdinanceArticle:
        supplementary_prefix = "부칙" if supplementary_index == 1 else f"부칙{supplementary_index}"
        if article.article_no == "부칙":
            return OrdinanceArticle(
                article_no=supplementary_prefix,
                article_title=article.article_title,
                paragraphs=article.paragraphs,
            )
        if article.article_no.startswith("제"):
            return OrdinanceArticle(
                article_no=f"{supplementary_prefix} {article.article_no}",
                article_title=article.article_title,
                paragraphs=article.paragraphs,
            )
        return article

    def _build_metadata(self, source_url: str, enactment_line: str, department_line: str) -> dict[str, Any]:
        effective_date = None
        match = EFFECTIVE_DATE_PATTERN.search(enactment_line)
        if match is not None:
            effective_date = match.group(1)

        metadata: dict[str, Any] = {
            "source_url": source_url,
            "enactment_line": enactment_line,
        }
        if effective_date is not None:
            metadata["effective_date"] = effective_date

        dept_match = MANAGING_DEPARTMENT_PATTERN.search(department_line)
        if dept_match is not None:
            metadata["department"] = self._normalize_whitespace(dept_match.group(1))
            metadata["phone"] = self._normalize_whitespace(dept_match.group(2))
        elif department_line:
            metadata["department_line"] = department_line
        return metadata

    def _parse_heading(self, heading_text: str, fallback_id: str) -> tuple[str, str]:
        if heading_text == "부 칙":
            return "부칙", "부칙"

        match = ARTICLE_HEADING_PATTERN.match(heading_text.replace(" ", ""))
        if match is not None:
            article_no = match.group(1)
            article_title = match.group(2) or ""
            return article_no, article_title
        if heading_text:
            return heading_text, ""
        return fallback_id or "본문", ""

    def _infer_paragraph_no(self, line_text: str, index: int) -> str:
        match = PARAGRAPH_LABEL_PATTERN.match(line_text)
        if match is not None:
            return match.group("label").rstrip(".")
        return "main" if index == 1 else str(index)

    def _extract_status_marker(self, cell_text: str, title: str) -> str:
        if cell_text.endswith(title):
            prefix = cell_text[: -len(title)].strip()
        else:
            prefix = cell_text.replace(title, "", 1).strip()
        return prefix.split()[0] if prefix else ""

    def _is_supplementary_block(self, block: Tag) -> bool:
        block_id = (block.get("id") or "").upper()
        return block_id.startswith("BUC")

    def _normalize_whitespace(self, value: str) -> str:
        return " ".join(value.replace("\xa0", " ").split())

    def _deduplicate_paragraph_numbers(self, paragraphs: list[OrdinanceParagraph]) -> list[OrdinanceParagraph]:
        seen: dict[str, int] = {}
        deduplicated: list[OrdinanceParagraph] = []
        for paragraph in paragraphs:
            count = seen.get(paragraph.paragraph_no, 0) + 1
            seen[paragraph.paragraph_no] = count
            paragraph_no = paragraph.paragraph_no if count == 1 else f"{paragraph.paragraph_no}#{count}"
            deduplicated.append(OrdinanceParagraph(paragraph_no=paragraph_no, text=paragraph.text))
        return deduplicated

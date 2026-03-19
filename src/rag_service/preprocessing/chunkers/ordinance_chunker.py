from rag_service.domain.documents import OrdinanceChunk, OrdinanceDocument


class OrdinanceChunker:
    """Create retrieval chunks while preserving ordinance article structure."""

    def chunk_document(self, payload: dict) -> list[OrdinanceChunk]:
        document = OrdinanceDocument.from_dict(payload)
        return self.chunk(document)

    def chunk(self, document: OrdinanceDocument) -> list[OrdinanceChunk]:
        chunks: list[OrdinanceChunk] = []
        for article in document.articles:
            if not article.paragraphs:
                chunk_id = f"{document.document_id}::{article.article_no}"
                chunks.append(
                    OrdinanceChunk(
                        chunk_id=chunk_id,
                        document_id=document.document_id,
                        ordinance_title=document.ordinance_title,
                        article_no=article.article_no,
                        article_title=article.article_title,
                        paragraph_no=None,
                        content=article.article_title,
                        metadata={"source_uri": document.source_uri},
                    )
                )
                continue

            for paragraph in article.paragraphs:
                chunk_id = f"{document.document_id}::{article.article_no}::{paragraph.paragraph_no}"
                content_parts = [part for part in (article.article_title, paragraph.text) if part]
                chunks.append(
                    OrdinanceChunk(
                        chunk_id=chunk_id,
                        document_id=document.document_id,
                        ordinance_title=document.ordinance_title,
                        article_no=article.article_no,
                        article_title=article.article_title,
                        paragraph_no=paragraph.paragraph_no,
                        content="\n".join(content_parts),
                        metadata={"source_uri": document.source_uri},
                    )
                )
        return chunks

import json
from pathlib import Path

from rag_service.domain.documents import OrdinanceDocument
from rag_service.ingestion.sources.elis.collector import ChuncheonElisCollector
from rag_service.ingestion.sources.elis.parser import ElisParser
from rag_service.preprocessing.chunkers.ordinance_chunker import OrdinanceChunker


class CollectionService:
    def collect_elis_chuncheon(self, root_dir: Path, page_size: int = 100, overwrite: bool = False) -> dict[str, int]:
        collector = ChuncheonElisCollector(root_dir=root_dir, page_size=page_size)
        return collector.collect(overwrite=overwrite)

    def normalize_elis_chuncheon(self, raw_root: Path, output_path: Path) -> dict[str, int]:
        parser = ElisParser()
        html_paths = sorted((raw_root / "html").glob("*.html"))
        documents: list[OrdinanceDocument] = []

        for path in html_paths:
            html = path.read_text(encoding="utf-8")
            document = parser.parse_document(html=html, source_url=self._build_source_url_from_path(path))
            documents.append(document)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as stream:
            for document in documents:
                stream.write(json.dumps(document.to_dict(), ensure_ascii=False) + "\n")

        return {"documents": len(documents)}

    def build_chunks_from_documents(self, input_path: Path, output_path: Path) -> dict[str, int]:
        chunker = OrdinanceChunker()
        document_count = 0
        chunk_count = 0

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with input_path.open("r", encoding="utf-8") as source, output_path.open("w", encoding="utf-8") as sink:
            for line in source:
                line = line.strip()
                if not line:
                    continue
                payload = json.loads(line)
                document = OrdinanceDocument.from_dict(payload)
                chunks = chunker.chunk(document)
                document_count += 1
                chunk_count += len(chunks)
                for chunk in chunks:
                    sink.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")

        return {"documents": document_count, "chunks": chunk_count}

    def _build_source_url_from_path(self, path: Path) -> str:
        stem = path.stem
        alr_no, hist_no = stem.split("_", maxsplit=1)
        return f"https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo={alr_no}&histNo={hist_no}&menuNm=allalr"

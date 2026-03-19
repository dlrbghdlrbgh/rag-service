from dataclasses import asdict
from pathlib import Path

from rag_service.ingestion.sources.elis.client import ChuncheonElisSearch, ElisClient
from rag_service.ingestion.sources.elis.parser import ElisParser
from rag_service.ingestion.storage import (
    RawManifestEntry,
    ensure_directory,
    manifest_to_rows,
    sha256_file,
    utc_timestamp,
    write_jsonl,
    write_text,
)


class ChuncheonElisCollector:
    def __init__(self, root_dir: Path, page_size: int = 100) -> None:
        self.root_dir = root_dir
        self.search = ChuncheonElisSearch(page_size=page_size)
        self.client = ElisClient(search=self.search)
        self.parser = ElisParser()

    @property
    def listings_dir(self) -> Path:
        return ensure_directory(self.root_dir / "listings")

    @property
    def html_dir(self) -> Path:
        return ensure_directory(self.root_dir / "html")

    @property
    def manifest_dir(self) -> Path:
        return ensure_directory(self.root_dir / "manifest")

    def collect(self, overwrite: bool = False, max_pages: int | None = None) -> dict[str, int]:
        search_html = self.client.fetch_search_page()
        csrf_token = self.client.extract_csrf_token(search_html)

        listing_manifest: list[RawManifestEntry] = []
        detail_manifest: list[RawManifestEntry] = []
        detail_count = 0
        page = 1
        total_pages = 1

        while page <= total_pages:
            if max_pages is not None and page > max_pages:
                break
            listing_html = self.client.fetch_listing_page(csrf_token=csrf_token, page=page)
            listing_page = self.parser.parse_listing_page(
                html=listing_html,
                page=page,
                page_size=self.search.page_size,
                detail_url_builder=self.client.build_detail_url,
            )
            total_pages = self.client.total_pages(listing_page.total_count)

            listing_path = self.listings_dir / f"page-{page:04d}.html"
            listing_hash = write_text(listing_path, listing_html)
            listing_manifest.append(
                RawManifestEntry(
                    kind="listing",
                    source_url=f"https://www.elis.go.kr/allalr/allAlrList",
                    fetched_at=utc_timestamp(),
                    local_path=str(listing_path),
                    sha256=listing_hash,
                    metadata={
                        "page": page,
                        "page_size": self.search.page_size,
                        "total_count": listing_page.total_count,
                        "entry_count": len(listing_page.entries),
                    },
                )
            )

            for entry in listing_page.entries:
                if entry.status_marker != "현":
                    continue

                detail_path = self.html_dir / f"{entry.alr_no}_{entry.hist_no}.html"
                if detail_path.exists() and not overwrite:
                    detail_hash = sha256_file(detail_path)
                else:
                    detail_html, detail_url = self.client.fetch_detail_html(alr_no=entry.alr_no, hist_no=entry.hist_no)
                    detail_hash = write_text(detail_path, detail_html)
                    entry.detail_url = detail_url
                detail_manifest.append(
                    RawManifestEntry(
                        kind="detail",
                        source_url=entry.detail_url,
                        fetched_at=utc_timestamp(),
                        local_path=str(detail_path),
                        sha256=detail_hash,
                        metadata=asdict(entry),
                    )
                )
                detail_count += 1
            page += 1

        write_jsonl(self.manifest_dir / "listing_manifest.jsonl", manifest_to_rows(listing_manifest))
        write_jsonl(self.manifest_dir / "detail_manifest.jsonl", manifest_to_rows(detail_manifest))
        return {
            "listing_pages": len(listing_manifest),
            "detail_documents": detail_count,
            "total_pages": total_pages,
        }

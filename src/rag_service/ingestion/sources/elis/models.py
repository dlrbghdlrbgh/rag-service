from dataclasses import dataclass, field


@dataclass(slots=True)
class ElisListingEntry:
    alr_no: str
    hist_no: str
    title: str
    status_marker: str
    jurisdiction: str
    revision_date: str
    document_type: str
    revision_kind: str
    department: str
    detail_url: str
    page: int


@dataclass(slots=True)
class ElisListingPage:
    page: int
    page_size: int
    total_count: int
    entries: list[ElisListingEntry] = field(default_factory=list)

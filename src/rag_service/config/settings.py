from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class PostgresSearchSettings:
    table_name: str = "ordinance_chunks"
    vector_column: str = "search_vector"
    content_column: str = "content"
    query_parser: str = "plainto_tsquery"
    rank_function: str = "ts_rank_cd"
    config: str = "simple"
    searchable_fields: tuple[str, ...] = ("ordinance_title", "article_title", "content")


@dataclass(slots=True)
class PathSettings:
    raw_data_dir: Path = Path("data/raw")
    interim_data_dir: Path = Path("data/interim")
    processed_data_dir: Path = Path("data/processed")
    qa_data_dir: Path = Path("data/qa")
    runs_dir: Path = Path("artifacts/runs")
    reports_dir: Path = Path("artifacts/reports")


@dataclass(slots=True)
class AppSettings:
    project_name: str = "rag-seervice"
    paths: PathSettings = field(default_factory=PathSettings)
    postgres_search: PostgresSearchSettings = field(default_factory=PostgresSearchSettings)

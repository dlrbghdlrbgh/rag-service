from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class RawManifestEntry:
    kind: str
    source_url: str
    fetched_at: str
    local_path: str
    sha256: str
    metadata: dict[str, Any] = field(default_factory=dict)


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_text(path: Path, content: str) -> str:
    ensure_directory(path.parent)
    path.write_text(content, encoding="utf-8")
    return sha256_text(content)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def utc_timestamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    ensure_directory(path.parent)
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def manifest_to_rows(entries: list[RawManifestEntry]) -> list[dict[str, Any]]:
    return [asdict(entry) for entry in entries]

from dataclasses import dataclass
import os
import re


IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(slots=True)
class PostgresSettings:
    dsn: str
    schema_name: str = "ordinance_articles"

    @classmethod
    def from_env(cls, schema_name: str = "ordinance_articles") -> "PostgresSettings":
        dsn = os.environ.get("RAG_POSTGRES_DSN") or os.environ.get("DATABASE_URL")
        if not dsn:
            raise ValueError("Set RAG_POSTGRES_DSN or DATABASE_URL before using PostgreSQL commands.")
        settings = cls(dsn=dsn, schema_name=schema_name)
        settings.validate()
        return settings

    def validate(self) -> None:
        if not IDENTIFIER_PATTERN.match(self.schema_name):
            raise ValueError(f"Invalid PostgreSQL schema name: {self.schema_name}")

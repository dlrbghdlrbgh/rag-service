from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

from rag_service.database.settings import PostgresSettings


class PostgresClient:
    def __init__(self, settings: PostgresSettings) -> None:
        self.settings = settings

    @contextmanager
    def connect(self) -> Iterator[psycopg.Connection]:
        with psycopg.connect(self.settings.dsn, row_factory=dict_row) as connection:
            yield connection

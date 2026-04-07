import argparse
import json
from pathlib import Path
from typing import Any

from rag_service.database.settings import PostgresSettings
from rag_service.domain.qa_pairs import QuestionAnswerExample, RetrievalRecord
from rag_service.services.collection_service import CollectionService
from rag_service.services.database_service import DatabaseService
from rag_service.preprocessing.chunkers.ordinance_chunker import OrdinanceChunker
from rag_service.retrieval.interfaces import SearchRequest
from rag_service.retrieval.lexical.postgresql_tsv import PostgresTSVectorLexicalAdapter
from rag_service.services.experiment_service import ExperimentService
from rag_service.services.search_service import SearchService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RAG service CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    preprocess = subparsers.add_parser("preprocess", help="Transform ordinance JSON into chunk JSONL")
    preprocess.add_argument("--input", required=True, type=Path, help="Path to ordinance JSON")
    preprocess.add_argument("--output", required=True, type=Path, help="Path to output JSONL")

    collect_elis = subparsers.add_parser("collect-elis-chuncheon", help="Collect Chuncheon current ordinances from ELIS")
    collect_elis.add_argument(
        "--root",
        default=Path("data/raw/sources/elis/chuncheon"),
        type=Path,
        help="Root directory for raw ELIS archive",
    )
    collect_elis.add_argument("--page-size", default=100, type=int, help="Listing page size")
    collect_elis.add_argument("--overwrite", action="store_true", help="Overwrite existing raw HTML files")

    normalize_elis = subparsers.add_parser(
        "normalize-elis-chuncheon",
        help="Normalize collected ELIS Chuncheon ordinance HTML into JSONL",
    )
    normalize_elis.add_argument(
        "--raw-root",
        default=Path("data/raw/sources/elis/chuncheon"),
        type=Path,
        help="Root directory for collected raw ELIS archive",
    )
    normalize_elis.add_argument(
        "--output",
        default=Path("data/interim/normalized/elis/chuncheon/ordinances.jsonl"),
        type=Path,
        help="Path to normalized JSONL output",
    )

    build_chunks = subparsers.add_parser(
        "build-chunks",
        help="Build chunk JSONL from normalized ordinance JSONL",
    )
    build_chunks.add_argument("--input", required=True, type=Path, help="Path to normalized JSONL")
    build_chunks.add_argument("--output", required=True, type=Path, help="Path to chunk JSONL")

    db_init = subparsers.add_parser("db-init", help="Create PostgreSQL ordinance_articles schema")
    db_init.add_argument("--schema", default="ordinance_articles", help="PostgreSQL schema name")

    db_load = subparsers.add_parser("db-load-elis-chuncheon", help="Load ELIS Chuncheon data into PostgreSQL")
    db_load.add_argument("--schema", default="ordinance_articles", help="PostgreSQL schema name")
    db_load.add_argument(
        "--manifest-dir",
        default=Path("data/raw/sources/elis/chuncheon/manifest"),
        type=Path,
        help="Path to raw manifest directory",
    )
    db_load.add_argument(
        "--documents",
        default=Path("data/interim/normalized/elis/chuncheon/ordinances.jsonl"),
        type=Path,
        help="Path to normalized ordinance JSONL",
    )
    db_load.add_argument(
        "--chunks",
        default=Path("data/processed/chunks/chuncheon_ordinance_chunks.jsonl"),
        type=Path,
        help="Path to chunk JSONL",
    )
    db_load.add_argument("--qa", type=Path, help="Optional QA JSONL path")

    db_search = subparsers.add_parser("db-search", help="Run PostgreSQL text search against stored chunks")
    db_search.add_argument("query", help="Search query")
    db_search.add_argument("--schema", default="ordinance_articles", help="PostgreSQL schema name")
    db_search.add_argument("--limit", default=5, type=int)
    db_search.add_argument("--parser", default="plainto_tsquery", choices=("plainto_tsquery", "websearch_to_tsquery"))
    db_search.add_argument("--rank", default="ts_rank_cd", choices=("ts_rank", "ts_rank_cd"))

    index_ddl = subparsers.add_parser("index-ddl", help="Print PostgreSQL lexical search DDL")
    index_ddl.add_argument("--schema", default="ordinance_articles")
    index_ddl.add_argument("--table", default="chunks")
    index_ddl.add_argument("--config", default="simple")

    search_plan = subparsers.add_parser("search-plan", help="Print PostgreSQL lexical search SQL")
    search_plan.add_argument("query", help="Search query")
    search_plan.add_argument("--limit", default=5, type=int)
    search_plan.add_argument("--parser", default="plainto_tsquery", choices=("plainto_tsquery", "websearch_to_tsquery"))
    search_plan.add_argument("--rank", default="ts_rank_cd", choices=("ts_rank", "ts_rank_cd"))

    evaluate = subparsers.add_parser("evaluate", help="Evaluate retrieval results from JSONL files")
    evaluate.add_argument("--examples", required=True, type=Path, help="Path to QA example JSONL")
    evaluate.add_argument("--retrieval", required=True, type=Path, help="Path to retrieval result JSONL")
    evaluate.add_argument("--output", required=True, type=Path, help="Path to report JSON")
    evaluate.add_argument("--k", default=5, type=int)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "preprocess":
        return run_preprocess(args.input, args.output)
    if args.command == "collect-elis-chuncheon":
        return run_collect_elis_chuncheon(args.root, args.page_size, args.overwrite)
    if args.command == "normalize-elis-chuncheon":
        return run_normalize_elis_chuncheon(args.raw_root, args.output)
    if args.command == "build-chunks":
        return run_build_chunks(args.input, args.output)
    if args.command == "db-init":
        return run_db_init(args.schema)
    if args.command == "db-load-elis-chuncheon":
        return run_db_load_elis_chuncheon(args.schema, args.manifest_dir, args.documents, args.chunks, args.qa)
    if args.command == "db-search":
        return run_db_search(args.query, args.schema, args.limit, args.parser, args.rank)
    if args.command == "index-ddl":
        return run_index_ddl(args.schema, args.table, args.config)
    if args.command == "search-plan":
        return run_search_plan(args.query, args.limit, args.parser, args.rank)
    if args.command == "evaluate":
        return run_evaluate(args.examples, args.retrieval, args.output, args.k)
    parser.error(f"Unsupported command: {args.command}")
    return 2


def run_preprocess(input_path: Path, output_path: Path) -> int:
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    chunker = OrdinanceChunker()
    chunks = chunker.chunk_document(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as stream:
        for chunk in chunks:
            stream.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")
    print(f"wrote {len(chunks)} chunks to {output_path}")
    return 0


def run_collect_elis_chuncheon(root_dir: Path, page_size: int, overwrite: bool) -> int:
    service = CollectionService()
    summary = service.collect_elis_chuncheon(root_dir=root_dir, page_size=page_size, overwrite=overwrite)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def run_normalize_elis_chuncheon(raw_root: Path, output_path: Path) -> int:
    service = CollectionService()
    summary = service.normalize_elis_chuncheon(raw_root=raw_root, output_path=output_path)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def run_build_chunks(input_path: Path, output_path: Path) -> int:
    service = CollectionService()
    summary = service.build_chunks_from_documents(input_path=input_path, output_path=output_path)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def run_db_init(schema_name: str) -> int:
    settings = PostgresSettings.from_env(schema_name=schema_name)
    service = DatabaseService(settings)
    service.initialize_schema()
    print(json.dumps({"schema": schema_name, "status": "initialized"}, ensure_ascii=False, indent=2))
    return 0


def run_db_load_elis_chuncheon(
    schema_name: str,
    manifest_dir: Path,
    documents_path: Path,
    chunks_path: Path,
    qa_path: Path | None,
) -> int:
    settings = PostgresSettings.from_env(schema_name=schema_name)
    service = DatabaseService(settings)
    summary = service.load_elis_chuncheon(
        manifest_dir=manifest_dir,
        documents_path=documents_path,
        chunks_path=chunks_path,
        qa_path=qa_path,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def run_db_search(query: str, schema_name: str, limit: int, parser_name: str, rank_function: str) -> int:
    settings = PostgresSettings.from_env(schema_name=schema_name)
    service = DatabaseService(settings)
    adapter = PostgresTSVectorLexicalAdapter(
        schema_name=schema_name,
        query_parser=parser_name,
        rank_function=rank_function,
    )
    plan = adapter.build_plan(SearchRequest(query=query, limit=limit))
    rows = service.execute_search_plan(plan)
    print(json.dumps({"plan": {"sql": plan.sql, "params": plan.params}, "rows": rows}, ensure_ascii=False, indent=2))
    return 0


def run_index_ddl(schema_name: str, table: str, config: str) -> int:
    adapter = PostgresTSVectorLexicalAdapter(schema_name=schema_name, table_name=table, config=config)
    print(adapter.build_index_ddl())
    return 0


def run_search_plan(query: str, limit: int, parser_name: str, rank_function: str) -> int:
    adapter = PostgresTSVectorLexicalAdapter(
        query_parser=parser_name,
        rank_function=rank_function,
    )
    service = SearchService(adapter)
    plan = service.create_lexical_plan(query=query, limit=limit)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


def run_evaluate(examples_path: Path, retrieval_path: Path, output_path: Path, k: int) -> int:
    examples = [QuestionAnswerExample(**row) for row in read_jsonl(examples_path)]
    retrieval = [RetrievalRecord(**row) for row in read_jsonl(retrieval_path)]
    service = ExperimentService()
    report = service.evaluate_retrieval(examples=examples, retrieval_records=retrieval, k=k)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote evaluation report to {output_path}")
    return 0


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows

#!/usr/bin/env python3
"""Retrieve relevant evidence from the private Gerrit review corpus."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ASCII_TOKEN = re.compile(r"[a-z_][a-z0-9_.-]*|\d+", re.IGNORECASE)
CHINESE_RUN = re.compile(r"[\u3400-\u9fff]+")


class CorpusNotFoundError(RuntimeError):
    """The private normalized corpus has not been generated."""


def tokenize(text: str) -> list[str]:
    lowered = text.lower()
    tokens = ASCII_TOKEN.findall(lowered)
    for match in CHINESE_RUN.finditer(lowered):
        run = match.group(0)
        tokens.append(run)
        tokens.extend(run[index : index + 2] for index in range(len(run) - 1))
    return tokens


def read_threads(corpus: Path) -> list[dict[str, Any]]:
    path = corpus / "derived" / "threads.jsonl"
    if not path.is_file():
        raise CorpusNotFoundError(
            f"missing {path}; run scripts/analyze_gerrit_reviews.py first"
        )
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise CorpusNotFoundError(
                    f"invalid JSON in {path} at line {line_number}"
                ) from exc
            if isinstance(record, dict):
                records.append(record)
    return records


def score_record(query: str, record: dict[str, Any]) -> int:
    query_tokens = Counter(tokenize(query))
    if not query_tokens:
        return 0
    categories = " ".join(str(value) for value in record.get("categories", []))
    document = " ".join(
        [
            str(record.get("root_message") or ""),
            str(record.get("file") or ""),
            str(record.get("subject") or ""),
            categories,
        ]
    ).lower()
    document_tokens = Counter(tokenize(document))
    score = 0
    for token, count in query_tokens.items():
        if token in document_tokens:
            if "_" in token:
                weight = 12
            elif len(token) >= 12:
                weight = 8
            elif len(token) >= 5:
                weight = 3
            else:
                weight = 1
            score += weight * min(count, document_tokens[token])
    normalized_query = " ".join(query.lower().split())
    if normalized_query and normalized_query in " ".join(document.split()):
        score += 8
    return score


def query_reviews(
    corpus: Path,
    query: str,
    *,
    project: str | None = None,
    file_prefix: str | None = None,
    category: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    results: list[dict[str, Any]] = []
    for record in read_threads(corpus):
        if not record.get("is_substantive"):
            continue
        if project and record.get("project") != project:
            continue
        if file_prefix and not str(record.get("file") or "").startswith(file_prefix):
            continue
        if category and category not in record.get("categories", []):
            continue
        score = score_record(query, record)
        if score <= 0:
            continue
        result = dict(record)
        result["score"] = score
        result["gerrit_url"] = (
            "https://gerrit.hygon.cn/c/"
            f"{record.get('project')}/+/{record.get('change_number')}"
        )
        results.append(result)

    results.sort(
        key=lambda record: (
            -int(record["score"]),
            str(record.get("project")),
            int(record.get("change_number") or 0),
            str(record.get("root_id")),
        )
    )
    return results[:limit]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Query the private hgcc Gerrit review corpus"
    )
    parser.add_argument("query")
    parser.add_argument("--corpus", type=Path, default=Path("review-data"))
    parser.add_argument("--project", choices=["hgcc", "hgcc-plugin"])
    parser.add_argument("--file-prefix")
    parser.add_argument("--category")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args(argv)
    try:
        results = query_reviews(
            args.corpus,
            args.query,
            project=args.project,
            file_prefix=args.file_prefix,
            category=args.category,
            limit=args.limit,
        )
    except CorpusNotFoundError as exc:
        parser.error(str(exc))
    print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

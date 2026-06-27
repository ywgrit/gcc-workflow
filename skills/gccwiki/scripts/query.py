#!/usr/bin/env python3
"""GCCWiki query tool — search wiki pages by keyword, tag, type, or IR level.

Usage:
  python3 scripts/query.py "how to iterate GIMPLE statements"
  python3 scripts/query.py --tag gsi-iteration --type technique
  python3 scripts/query.py --ir-level gimple --type pass
  python3 scripts/query.py --confidence verified --limit 10
  python3 scripts/query.py --compact
  python3 scripts/query.py --paths-only
"""

import argparse
import os
import re
import sys
import yaml
from pathlib import Path

WIKI_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKI_ROOT / "wiki"
ALIASES_FILE = WIKI_ROOT / "data" / "aliases.yaml"

FAST_PATH_BOOSTS = [
    (
        re.compile(
            r"\b(how do i add my own optimization|add my own optimization|add optimization|new optimization)\b",
            re.IGNORECASE,
        ),
        {
            "component-passes": 100,
            "technique-match-pd": 95,
            "component-match-pd": 90,
        },
    ),
]

NON_GIMPLE_OPT_QUERY = re.compile(
    r"\b(rtl|ipa|register transfer|interprocedural|inter-procedural)\b",
    re.IGNORECASE,
)

RTL_OPT_QUERY = re.compile(
    r"\b(rtl|register transfer)\b",
    re.IGNORECASE,
)

PASS_REGISTRATION_QUERY = re.compile(
    r"\b(where do i register|pass registration|passes\.def|register (?:a |an |the )?(?:[a-z0-9_-]+ )*pass)\b",
    re.IGNORECASE,
)

EXPLICIT_MATCH_PD_QUERY = re.compile(
    r"\b(match\.pd|gimple_simplify|match and simplify)\b",
    re.IGNORECASE,
)

EXPLICIT_GIMPLE_QUERY = re.compile(
    r"\b(gimple|gsi|gimple_stmt|gimple statement)\b",
    re.IGNORECASE,
)

NON_GIMPLE_SUPPRESSED_PAGES = {"technique-match-pd", "component-match-pd"}


def parse_frontmatter(filepath):
    """Extract YAML frontmatter from a markdown file."""
    with open(filepath) as f:
        content = f.read()
    # Match YAML frontmatter between --- markers
    m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}


def load_all_pages():
    """Load all wiki pages with their frontmatter."""
    pages = []
    for md_file in sorted(WIKI_DIR.rglob("*.md")):
        fm = parse_frontmatter(md_file)
        if fm.get("id"):
            fm["_path"] = str(md_file.relative_to(WIKI_ROOT))
            fm["_relpath"] = str(md_file.relative_to(WIKI_ROOT))
            pages.append(fm)
    return pages


def load_aliases():
    """Load canonical term aliases for keyword expansion."""
    if not ALIASES_FILE.exists():
        return {}
    with open(ALIASES_FILE) as f:
        return yaml.safe_load(f) or {}


def normalize_keywords(keywords):
    """Keep phrases and split them into searchable terms."""
    normalized = set()
    for kw in keywords:
        if not kw:
            continue
        normalized.add(kw)
        normalized.update(
            part for part in re.split(r"[^A-Za-z0-9_.*+-]+", kw) if len(part) > 1
        )
    return normalized


def expand_keywords(keywords, aliases):
    """Expand user keywords with matching canonical terms and synonyms."""
    expanded = normalize_keywords(keywords)
    search_text = " ".join(sorted(kw.lower() for kw in expanded))

    for canonical, synonyms in aliases.items():
        terms = [canonical] + list(synonyms or [])
        if any(term.lower() in search_text for term in terms):
            expanded.update(terms)
            expanded.add(canonical)

    return sorted(expanded)


def fast_path_boosts(query):
    """Return page-id score boosts for common task-shaped queries."""
    if NON_GIMPLE_OPT_QUERY.search(query):
        if PASS_REGISTRATION_QUERY.search(query):
            return {"component-passes": 100}
        return {}
    boosts = {}
    for pattern, page_boosts in FAST_PATH_BOOSTS:
        if pattern.search(query):
            boosts.update(page_boosts)
    return boosts


def suppress_for_non_gimple_query(query, fm):
    """Avoid routing RTL/IPA tasks to GIMPLE-only technique pages."""
    if not NON_GIMPLE_OPT_QUERY.search(query) or EXPLICIT_MATCH_PD_QUERY.search(query) or EXPLICIT_GIMPLE_QUERY.search(query):
        return False
    if fm.get("id") in NON_GIMPLE_SUPPRESSED_PAGES:
        return True
    return bool(RTL_OPT_QUERY.search(query)) and fm.get("type") == "technique" and fm.get("ir_level") == "gimple"


def read_body(filepath):
    """Read the page body after YAML frontmatter."""
    with open(filepath) as f:
        content = f.read()
    return re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, flags=re.DOTALL)


def weighted_metadata_texts(fm):
    """Build searchable metadata buckets with descending relevance."""
    primary = [
        fm.get("id", ""),
        fm.get("title", ""),
    ]
    primary.extend(fm.get("tags", []) or [])

    secondary = [
        fm.get("type", ""),
        fm.get("ir_level", ""),
        fm.get("pass_category", ""),
        fm.get("source_file", ""),
        fm.get("_path", ""),
    ]
    secondary.extend(fm.get("related", []) or [])
    secondary.extend(fm.get("sources", []) or [])

    return (
        " ".join(str(field) for field in primary if field).lower(),
        " ".join(str(field) for field in secondary if field).lower(),
    )


def score_page(fm, filepath, keywords):
    """Score keyword matches across metadata and body."""
    primary_metadata, secondary_metadata = weighted_metadata_texts(fm)
    body_lower = read_body(filepath).lower()
    score = 0
    for kw in keywords:
        needle = kw.lower()
        if not needle:
            continue
        if needle in primary_metadata:
            score += 10
        if needle in secondary_metadata:
            score += 3
        if needle in body_lower:
            score += 1
    return score


def format_page(fm, compact=False):
    """Format a page for display."""
    if compact:
        return f"[{fm['id']}] {fm.get('title','')} ({fm.get('type','')}, {fm.get('ir_level','n/a')})"
    lines = [f"## {fm.get('title','')}"]
    lines.append(f"  id: {fm['id']}")
    lines.append(f"  type: {fm.get('type','')}")
    lines.append(f"  ir_level: {fm.get('ir_level','n/a')}")
    lines.append(f"  confidence: {fm.get('confidence','n/a')}")
    tags = fm.get("tags", [])
    if tags:
        lines.append(f"  tags: {', '.join(tags)}")
    related = fm.get("related", [])
    if related:
        lines.append(f"  related: {', '.join(related)}")
    sources = fm.get("sources", [])
    if sources:
        lines.append(f"  sources: {', '.join(sources)}")
    lines.append(f"  file: {fm.get('_path','')}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Search GCCWiki pages")
    parser.add_argument("keywords", nargs="*", help="Keywords to search in body text")
    parser.add_argument("--tag", help="Filter by tag")
    parser.add_argument("--type", help="Filter by page type (pass, technique, pattern, convention, component)")
    parser.add_argument("--ir-level", dest="ir_level", help="Filter by IR level (gimple, rtl, ipa)")
    parser.add_argument("--confidence", help="Filter by confidence (verified, source-reported, inferred)")
    parser.add_argument("--limit", type=int, default=20, help="Max results")
    parser.add_argument("--compact", action="store_true", help="Compact output")
    parser.add_argument("--paths-only", dest="paths_only", action="store_true", help="Only show file paths")
    args = parser.parse_args()

    pages = load_all_pages()
    aliases = load_aliases()
    raw_query = " ".join(args.keywords)
    keywords = expand_keywords(args.keywords, aliases)
    boosts = fast_path_boosts(raw_query)
    scored_results = []

    for fm in pages:
        # Apply filters
        if args.type and fm.get("type") != args.type:
            continue
        if args.ir_level and fm.get("ir_level") != args.ir_level:
            continue
        if args.tag:
            tags = fm.get("tags", [])
            if args.tag not in tags:
                continue
        if args.confidence and fm.get("confidence") != args.confidence:
            continue

        if keywords:
            filepath = WIKI_ROOT / fm["_path"]
            score = score_page(fm, filepath, keywords)
            score += boosts.get(fm.get("id"), 0)
            if suppress_for_non_gimple_query(raw_query, fm):
                continue
            if score == 0:
                continue
        else:
            score = 0

        scored_results.append((score, fm))

    scored_results.sort(key=lambda item: (-item[0], item[1].get("id", "")))
    results = [fm for _, fm in scored_results[:args.limit]]

    if not results:
        print("No results found.")
        return

    for fm in results:
        if args.paths_only:
            print(fm["_path"])
        else:
            print(format_page(fm, compact=args.compact))
            if not args.compact:
                print()


if __name__ == "__main__":
    main()

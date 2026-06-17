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


def search_body(filepath, keywords):
    """Check if any keyword appears in the page body (after frontmatter)."""
    with open(filepath) as f:
        content = f.read()
    # Strip frontmatter
    body = re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, flags=re.DOTALL)
    body_lower = body.lower()
    for kw in keywords:
        if kw.lower() in body_lower:
            return True
    return False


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
    results = []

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

        # Keyword search in body
        if args.keywords:
            filepath = WIKI_ROOT / fm["_path"]
            if not search_body(filepath, args.keywords):
                continue

        results.append(fm)

    # Limit results
    results = results[:args.limit]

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

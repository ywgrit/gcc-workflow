#!/usr/bin/env python3
"""GCCWiki page fetcher — get a page by id or path.

Usage:
  python3 scripts/get_page.py pass-ccp
  python3 scripts/get_page.py pass-ccp technique-ssa-update
  python3 scripts/get_page.py pass-ccp --body-only
  python3 scripts/get_page.py pass-ccp --follow-sources
  python3 scripts/get_page.py wiki/passes/ccp.md
"""

import argparse
import os
import re
import sys
import yaml
from pathlib import Path

WIKI_ROOT = Path(__file__).resolve().parent.parent


def find_by_id(page_id):
    """Find a page by its id in frontmatter."""
    for md_file in sorted(Path(WIKI_ROOT).rglob("*.md")):
        with open(md_file) as f:
            content = f.read()
        m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not m:
            continue
        try:
            fm = yaml.safe_load(m.group(1))
        except yaml.YAMLError:
            continue
        if fm and fm.get("id") == page_id:
            return md_file, fm, content
    return None, None, None


def find_by_path(page_path):
    """Find a page by relative path from wiki root."""
    target = WIKI_ROOT / page_path
    if target.exists():
        with open(target) as f:
            content = f.read()
        m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        fm = yaml.safe_load(m.group(1)) if m else {}
        return target, fm, content
    return None, None, None


def resolve_source(source_id):
    """Find a source file by its id."""
    sources_dir = WIKI_ROOT / "sources"
    for src_file in sorted(sources_dir.rglob("*.md")):
        with open(src_file) as f:
            content = f.read()
        m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not m:
            continue
        try:
            fm = yaml.safe_load(m.group(1))
        except yaml.YAMLError:
            continue
        if fm and fm.get("id") == source_id:
            return src_file, fm, content
    return None, None, None


def format_page(filepath, fm, content, body_only=False):
    """Format a page for output."""
    if body_only:
        return re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, flags=re.DOTALL)

    lines = [f"# {fm.get('title','')}"]
    lines.append(f"id: {fm.get('id','')}")
    lines.append(f"type: {fm.get('type','')}")
    lines.append(f"ir_level: {fm.get('ir_level','n/a')}")
    lines.append(f"confidence: {fm.get('confidence','n/a')}")
    tags = fm.get("tags", [])
    if tags:
        lines.append(f"tags: {', '.join(tags)}")
    related = fm.get("related", [])
    if related:
        lines.append(f"related: {', '.join(related)}")
    sources = fm.get("sources", [])
    if sources:
        lines.append(f"sources: {', '.join(sources)}")
    lines.append(f"file: {filepath.relative_to(WIKI_ROOT)}")
    lines.append("")
    lines.append(re.sub(r'^---\s*\n.*?\n---\s*\n', '', content, flags=re.DOTALL))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Fetch a GCCWiki page")
    parser.add_argument("targets", nargs="+", help="Page IDs (e.g. pass-ccp) or relative paths (e.g. wiki/passes/ccp.md)")
    parser.add_argument("--body-only", dest="body_only", action="store_true", help="Only show body, no frontmatter")
    parser.add_argument("--follow-sources", dest="follow_sources", action="store_true", help="Also print source pages")
    args = parser.parse_args()

    for index, target in enumerate(args.targets):
        if index:
            print(f"\n{'='*60}\n")

        # Try by path first, then by id
        filepath, fm, content = find_by_path(target)
        if filepath is None:
            filepath, fm, content = find_by_id(target)

        if filepath is None:
            print(f"Page not found: {target}", file=sys.stderr)
            sys.exit(1)

        print(format_page(filepath, fm, content, body_only=args.body_only))

        if args.follow_sources:
            for src_id in fm.get("sources", []):
                src_path, src_fm, src_content = resolve_source(src_id)
                if src_path:
                    print(f"\n{'='*60}")
                    print(f"Source: {src_id}")
                    print(f"{'='*60}")
                    print(format_page(src_path, src_fm, src_content, body_only=args.body_only))
                else:
                    print(f"\nSource not found: {src_id}")


if __name__ == "__main__":
    main()

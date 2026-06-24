#!/usr/bin/env python3
"""GCCWiki regex search — search across wiki page bodies.

Usage:
  python3 scripts/grep_wiki.py "gsi_replace"
  python3 scripts/grep_wiki.py "gsi_replace" --only wiki
  python3 scripts/grep_wiki.py "VFOLD" "gimple_build" --any
  python3 scripts/grep_wiki.py --help
"""

import argparse
import re
import sys
from pathlib import Path

WIKI_ROOT = Path(__file__).resolve().parent.parent


def grep_file(filepath, patterns, match_any=False):
    """Search a file for regex patterns. Returns list of (line_number, line_text) matches."""
    with open(filepath) as f:
        lines = f.readlines()
    matches = []
    for i, line in enumerate(lines, 1):
        if match_any:
            if any(re.search(p, line) for p in patterns):
                matches.append((i, line.rstrip()))
        else:
            if all(re.search(p, line) for p in patterns):
                matches.append((i, line.rstrip()))
    return matches


def main():
    parser = argparse.ArgumentParser(description="Regex search across GCCWiki pages")
    parser.add_argument("patterns", nargs="+", help="Regex patterns to search for")
    parser.add_argument("--only", choices=["wiki", "sources"], help="Restrict to wiki/ or sources/")
    parser.add_argument("--any", dest="match_any", action="store_true", help="Match any pattern (default: all)")
    args = parser.parse_args()

    search_dirs = []
    if args.only == "wiki":
        search_dirs = [WIKI_ROOT / "wiki"]
    elif args.only == "sources":
        search_dirs = [WIKI_ROOT / "sources"]
    else:
        search_dirs = [WIKI_ROOT / "wiki", WIKI_ROOT / "sources"]

    found = 0
    for search_dir in search_dirs:
        if not search_dir.exists():
            continue
        for md_file in sorted(search_dir.rglob("*.md")):
            relpath = md_file.relative_to(WIKI_ROOT)
            matches = grep_file(md_file, args.patterns, match_any=args.match_any)
            if matches:
                found += len(matches)
                print(f"\n{relpath}:")
                for lineno, line in matches:
                    # Truncate long lines
                    display = line[:200] + ("..." if len(line) > 200 else "")
                    print(f"  {lineno}: {display}")

    print(f"\n{found} match(es) found.")


if __name__ == "__main__":
    main()

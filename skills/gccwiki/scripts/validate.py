#!/usr/bin/env python3
"""GCCWiki validator — validate all page frontmatter against the schema.

Usage:
  python3 scripts/validate.py
  python3 scripts/validate.py --verbose
"""

import argparse
import os
import re
import sys
import yaml
from collections import defaultdict
from pathlib import Path

WIKI_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKI_ROOT / "wiki"
SOURCES_DIR = WIKI_ROOT / "sources"
DATA_DIR = WIKI_ROOT / "data"


def load_tags():
    """Load controlled vocabulary from tags.yaml."""
    tags_file = DATA_DIR / "tags.yaml"
    if not tags_file.exists():
        return set(), set(), set(), set(), set(), set()
    with open(tags_file) as f:
        data = yaml.safe_load(f) or {}

    all_tags = set()
    for category in ["ir_levels", "pass_categories", "techniques", "components",
                     "convention_types", "confidence", "source_categories"]:
        for tag in data.get(category, []):
            all_tags.add(tag)
    return (set(data.get("ir_levels", [])),
            set(data.get("pass_categories", [])),
            set(data.get("techniques", [])),
            set(data.get("components", [])),
            set(data.get("convention_types", [])),
            set(data.get("confidence", [])),
            set(data.get("source_categories", [])))


def parse_frontmatter(path):
    """Return a markdown file's YAML frontmatter, or None when absent/invalid."""
    with open(path) as f:
        content = f.read()

    m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not m:
        return None

    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None


def load_all_ids():
    """Load all declared page/source IDs in the knowledge base."""
    ids = set()
    for md_file in sorted(WIKI_ROOT.rglob("*.md")):
        fm = parse_frontmatter(md_file)
        if fm and fm.get("id"):
            ids.add(fm["id"])
    return ids


# Required fields by page type
REQUIRED_FIELDS = {
    "pass": ["id", "title", "type", "ir_level", "tags", "confidence", "sources", "related"],
    "technique": ["id", "title", "type", "ir_level", "tags", "confidence", "sources", "related"],
    "pattern": ["id", "title", "type", "tags", "symptoms", "candidate_fixes", "confidence", "sources", "related"],
    "convention": ["id", "title", "type", "tags", "confidence", "sources", "related"],
    "component": ["id", "title", "type", "tags", "confidence", "sources", "related"],
    "source": ["id", "title", "type", "source_category", "confidence"],
}

ID_PREFIXES = {
    "pass": "pass-",
    "technique": "technique-",
    "pattern": "pattern-",
    "convention": "convention-",
    "component": "component-",
}


def validate_frontmatter(fm, filepath, tags_data, all_ids):
    """Validate a single page's frontmatter. Returns list of errors."""
    errors = []
    (ir_levels, pass_cats, techniques, components,
     convention_types, confidence_levels, source_cats) = tags_data

    page_type = fm.get("type")
    if not page_type:
        errors.append("Missing 'type' field")
        return errors

    # Check required fields
    required = REQUIRED_FIELDS.get(page_type, ["id", "title", "type", "tags", "confidence"])
    for field in required:
        if field not in fm:
            errors.append(f"Missing required field: '{field}'")

    # Check id prefix
    pid = fm.get("id", "")
    expected_prefix = ID_PREFIXES.get(page_type)
    if expected_prefix and pid and not pid.startswith(expected_prefix):
        errors.append(f"ID '{pid}' should start with '{expected_prefix}'")

    # Check confidence
    conf = fm.get("confidence")
    if conf and confidence_levels and conf not in confidence_levels:
        errors.append(f"Unknown confidence '{conf}'. Valid: {confidence_levels}")

    # Check ir_level
    ir = fm.get("ir_level")
    if ir and ir_levels and ir not in ir_levels:
        errors.append(f"Unknown ir_level '{ir}'. Valid: {ir_levels}")

    # Check tags
    all_valid_tags = (ir_levels | pass_cats | techniques | components |
                      convention_types | confidence_levels | source_cats)
    if all_valid_tags:
        for tag in fm.get("tags", []):
            if tag not in all_valid_tags:
                errors.append(f"Unknown tag '{tag}'")

    # Check cross-reference integrity for synthesized wiki pages.
    if str(filepath).startswith("wiki/"):
        for field in ("sources", "related"):
            refs = fm.get(field, [])
            if refs is None:
                continue
            if not isinstance(refs, list):
                errors.append(f"Field '{field}' should be a list")
                continue
            for ref_id in refs:
                if ref_id not in all_ids:
                    errors.append(f"Missing {field} reference: '{ref_id}'")

    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate GCCWiki pages")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show all pages, not just errors")
    args = parser.parse_args()

    tags_data = load_tags()
    declared_ids = load_all_ids()
    all_errors = defaultdict(list)
    seen_ids = set()
    total = 0
    validated = 0

    for md_file in sorted(WIKI_DIR.rglob("*.md")):
        total += 1
        relpath = str(md_file.relative_to(WIKI_ROOT))
        with open(md_file) as f:
            content = f.read()

        m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not m:
            all_errors[relpath].append("No frontmatter found")
            continue

        try:
            fm = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            all_errors[relpath].append(f"YAML parse error: {e}")
            continue

        if fm is None:
            all_errors[relpath].append("Empty frontmatter")
            continue

        errors = validate_frontmatter(fm, relpath, tags_data, declared_ids)
        if errors:
            all_errors[relpath].extend(errors)
        else:
            validated += 1

        # Check for duplicate IDs
        pid = fm.get("id")
        if pid:
            if pid in seen_ids:
                all_errors[relpath].append(f"Duplicate ID: {pid}")
            seen_ids.add(pid)

        if args.verbose:
            status = "OK" if not errors else f"FAIL ({len(errors)} errors)"
            print(f"  {relpath}: {status}")

    # Report
    print(f"\n=== Validation Report ===")
    print(f"Total pages: {total}")
    print(f"Valid: {validated}")
    print(f"Errors: {total - validated}")
    print(f"Unique IDs: {len(seen_ids)}")

    if all_errors:
        print(f"\n--- Errors ---")
        for path, errs in sorted(all_errors.items()):
            print(f"\n{path}:")
            for e in errs:
                print(f"  ✗ {e}")

    return 0 if not all_errors else 1


if __name__ == "__main__":
    sys.exit(main())

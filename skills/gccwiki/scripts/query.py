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
import json
import os
import re
import sys
import yaml
from pathlib import Path

WIKI_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = WIKI_ROOT / "wiki"
ALIASES_FILE = WIKI_ROOT / "data" / "aliases.yaml"
GRAPH_JSON = WIKI_ROOT / "graph" / "graph.json"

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
    r"\b(gimple|gsi|gimple_stmt|gimple statement|gimple_[A-Za-z0-9_]+)\b",
    re.IGNORECASE,
)

NON_GIMPLE_SUPPRESSED_PAGES = {"technique-match-pd", "component-match-pd"}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "does", "for",
    "from", "how", "i", "in", "into", "is", "it", "my", "new", "now", "of",
    "or", "should", "the", "to", "what", "when", "where", "which", "with",
}


def term_matches(term, text):
    """Match an alias term without allowing short ASCII terms inside symbols."""
    if not term:
        return False
    escaped = re.escape(term.lower())
    escaped = re.sub(r"\\\s+", r"\\s+", escaped)
    if re.search(r"[^\x00-\x7f]", term):
        return re.search(escaped, text, re.IGNORECASE) is not None
    if re.match(r"[A-Za-z0-9_]", term[0]):
        escaped = rf"(?<![A-Za-z0-9_]){escaped}"
    if re.match(r"[A-Za-z0-9_]", term[-1]):
        escaped = rf"{escaped}(?![A-Za-z0-9_])"
    return re.search(escaped, text, re.IGNORECASE) is not None


def is_searchable_keyword(keyword):
    """Drop query filler words before they can score common page body text."""
    if not keyword:
        return False
    lowered = keyword.lower().strip()
    if lowered in STOPWORDS:
        return False
    if re.search(r"[^\x00-\x7f]", keyword):
        return True
    if is_strong_keyword(keyword):
        return True
    return len(lowered) > 1


def query_contains_any(query, terms):
    """Return true when a query contains any term with alias-style boundaries."""
    text = query.lower()
    return any(term_matches(term.lower(), text) for term in terms)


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
        variants = {kw}
        if "-" in kw:
            variants.add(kw.replace("-", " "))
        if "/" in kw:
            variants.add(kw.replace("/", " "))
            variants.add(kw.replace("/", "-"))
        if re.search(r"\s", kw):
            variants.add(re.sub(r"\s+", "-", kw.strip()))

        normalized.update(variant for variant in variants if is_searchable_keyword(variant))
        normalized.update(
            part
            for variant in variants
            for part in re.split(r"[^A-Za-z0-9_.*+-]+", variant)
            if is_searchable_keyword(part)
        )
    return normalized


def expand_keywords(keywords, aliases):
    """Expand user keywords with matching canonical terms and synonyms."""
    expanded = normalize_keywords(keywords)
    search_text = " ".join(sorted(kw.lower() for kw in expanded))

    for canonical, synonyms in aliases.items():
        terms = [canonical] + list(synonyms or [])
        if any(term_matches(term.lower(), search_text) for term in terms):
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

    if query_contains_any(query, ["pass type", "pass types", "kinds of gcc passes", "GIMPLE_PASS", "RTL_PASS", "IPA_PASS", "有哪些 pass", "pass 类型", "pass 分几类"]):
        boosts["component-passes"] = max(boosts.get("component-passes", 0), 120)

    if PASS_REGISTRATION_QUERY.search(query) or query_contains_any(query, ["passes.def", "NEXT_PASS", "怎么注册", "加到哪里"]):
        boosts["component-passes"] = max(boosts.get("component-passes", 0), 120)

    if query_contains_any(query, ["update_stmt", "TODO_update_ssa", "SSA repair", "repair SSA", "SSA update", "更新 SSA", "修复 SSA", "维护 SSA", "替换后更新"]):
        boosts["technique-ssa-update"] = max(boosts.get("technique-ssa-update", 0), 120)

    if query_contains_any(query, ["gimple_stmt_iterator", "iterate GIMPLE statements", "statement iterator", "walk statements", "遍历 gimple", "遍历 statement", "遍历 basic block", "语句迭代"]):
        boosts["technique-gsi-iteration"] = max(boosts.get("technique-gsi-iteration", 0), 120)

    if query_contains_any(query, ["scan-tree-dump", "dg-do", "dg-final", "testsuite directive", "dump check"]):
        boosts["convention-test-naming"] = max(boosts.get("convention-test-naming", 0), 120)

    if query_contains_any(query, ["compare gimple dumps", "gimple dump equivalence", "structural equivalence", "semantic equivalence", "structurally equivalent"]):
        boosts["convention-gimple-equivalence"] = max(boosts.get("convention-gimple-equivalence", 0), 120)

    if query_contains_any(query, ["ice", "internal compiler error", "segmentation fault", "compiler crash", "diagnose ice"]):
        boosts["pattern-ice-diagnosis"] = max(boosts.get("pattern-ice-diagnosis", 0), 120)

    if query_contains_any(query, ["wrong code", "wrong-code", "miscompile", "miscompilation", "incorrect output"]):
        boosts["pattern-wrong-code-narrowing"] = max(boosts.get("pattern-wrong-code-narrowing", 0), 120)

    if query_contains_any(query, ["compile time overhead", "compile-time overhead", "compile time regression", "-ftime-report", "slow pass"]):
        boosts["pattern-compile-time-regression"] = max(boosts.get("pattern-compile-time-regression", 0), 140)

    if query_contains_any(query, ["make check-gcc", "new failure", "regression isolation", "compare_tests", "isolate regression"]):
        boosts["pattern-regression-isolation"] = max(boosts.get("pattern-regression-isolation", 0), 140)

    if query_contains_any(query, ["dump_file", "dump_printf", "dump_printf_loc", "dump output", "-fdump-tree", "-fdump-rtl"]):
        boosts["technique-dump-output"] = max(boosts.get("technique-dump-output", 0), 140)

    migration_query = query_contains_any(query, ["deprecated", "deprecation", "replaced", "replacement", "migrate", "migration", "old api", "changed"])
    if migration_query:
        if query_contains_any(query, ["bsi_start", "block_stmt_iterator", "gsi_replace", "gimple api"]):
            boosts["migration-gimple-api"] = max(boosts.get("migration-gimple-api", 0), 180)
            boosts["technique-gsi-iteration"] = max(boosts.get("technique-gsi-iteration", 0), 100)
            boosts["technique-ssa-update"] = max(boosts.get("technique-ssa-update", 0), 60)
        if query_contains_any(query, ["tree_opt_pass", "opt_pass", "execute signature", "pass api"]):
            boosts["migration-pass-api"] = max(boosts.get("migration-pass-api", 0), 180)
        if query_contains_any(query, ["value_range", "vrange", "irange", "frange", "prange"]):
            boosts["migration-value-range"] = max(boosts.get("migration-value-range", 0), 180)

    if query_contains_any(query, ["may alias", "memory refs", "refs_may_alias_p", "alias oracle", "points-to", "TBAA"]):
        boosts["component-alias"] = max(boosts.get("component-alias", 0), 140)

    if query_contains_any(query, ["__builtin", "BUILT_IN", "builtin function", "builtin folding"]):
        boosts["component-builtins"] = max(boosts.get("component-builtins", 0), 160)

    if query_contains_any(query, ["CFG", "control flow graph"]) and query_contains_any(query, ["edge", "edges", "basic block", "basic blocks"]):
        boosts["component-cfg"] = max(boosts.get("component-cfg", 0), 140)

    if query_contains_any(query, ["reload", "constraints", "constraint satisfaction"]) and query_contains_any(query, ["LRA", "IRA"]):
        boosts["pass-lra"] = max(boosts.get("pass-lra", 0), 140)

    if query_contains_any(query, ["diamond CFG", "conditional expression", "conditional move", "phiopt", "PHI optimization"]):
        boosts["pass-phiopt"] = max(boosts.get("pass-phiopt", 0), 140)

    value_range_query = query_contains_any(query, ["value range", "value ranges", "value_range", "irange", "frange", "prange", "get_range_query", "range_of_expr"])
    taxonomy_query = query_contains_any(query, ["what is", "what are", "kinds", "types", "type", "是什么", "有哪些", "类型", "分类"])
    usage_query = query_contains_any(query, ["how to use", "use", "prove", "fold", "get_range_query", "range_of_expr", "怎么用", "判断"])
    if value_range_query and taxonomy_query and not query_contains_any(query, ["get_range_query", "range_of_expr"]):
        boosts["component-value-range"] = max(boosts.get("component-value-range", 0), 400)
        if not query_contains_any(query, ["deprecated", "deprecation", "replaced", "replacement", "migrate", "migration", "old api", "changed"]):
            boosts["migration-value-range"] = min(boosts.get("migration-value-range", 0), -300)
    if value_range_query and usage_query:
        boosts["technique-value-range"] = max(boosts.get("technique-value-range", 0), 120)

    if query_contains_any(query, ["machine description", "define_insn"]):
        if query_contains_any(query, ["combine"]) and query_contains_any(query, ["use", "uses", "使用", "如何使用", "define_insn"]):
            boosts["pass-combine"] = max(boosts.get("pass-combine", 0), 120)
            boosts["component-target"] = max(boosts.get("component-target", 0), 40)
        elif query_contains_any(query, ["是什么", "what is", "belongs to", "component"]):
            boosts["component-target"] = max(boosts.get("component-target", 0), 120)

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
    primary.extend(fm.get("aliases", []) or [])
    primary.extend(fm.get("intents", []) or [])

    secondary = [
        fm.get("type", ""),
        fm.get("ir_level", ""),
        fm.get("pass_category", ""),
        fm.get("convention_type", ""),
        fm.get("source_file", ""),
        fm.get("_path", ""),
    ]
    secondary.extend(fm.get("related", []) or [])
    secondary.extend(fm.get("sources", []) or [])

    return (
        " ".join(str(field) for field in primary if field).lower(),
        " ".join(str(field) for field in secondary if field).lower(),
    )


def is_strong_keyword(keyword):
    """Give exact APIs, directives, dump flags, and symbols more weight."""
    return bool(
        re.search(r"[_.*+-]", keyword)
        or re.match(r"(dg-|scan-|TODO_|[A-Z]+_PASS)", keyword)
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
            score += 6 if is_strong_keyword(kw) else 1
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


def load_graph_neighbors():
    """Load graph adjacency from graph.json, ordered by relationship strength."""
    if not GRAPH_JSON.exists():
        return {}
    try:
        graph = json.loads(GRAPH_JSON.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

    edge_priority = {
        "RELATED": 0,
        "MARKDOWN": 1,
        "SOURCE": 2,
        "INFERRED": 3,
        "AMBIGUOUS": 4,
        "SAME_TAG": 8,
        "SAME_IR": 9,
    }
    neighbors = {}
    for edge in graph.get("edges", []):
        src = edge.get("from")
        dst = edge.get("to")
        if not src or not dst:
            continue
        priority = edge_priority.get(edge.get("type"), 9)
        confidence = float(edge.get("confidence", 0.0))
        neighbors.setdefault(src, []).append((priority, -confidence, dst))

    return {
        src: [dst for _priority, _confidence, dst in sorted(items)]
        for src, items in neighbors.items()
    }


def expand_with_graph(results, pages_by_id, limit, seed_limit=1):
    """Insert graph neighbors after top seed pages, preserving deterministic order."""
    if not results or limit <= 0:
        return results[:limit]

    neighbors = load_graph_neighbors()
    if not neighbors:
        return results[:limit]

    expanded = []
    seen = set()
    seeds = results[: max(1, min(seed_limit, limit, len(results)))]

    for fm in seeds:
        expanded.append(fm)
        seen.add(fm["id"])

    for fm in seeds:
        for neighbor_id in neighbors.get(fm["id"], []):
            if neighbor_id in seen:
                continue
            neighbor = pages_by_id.get(neighbor_id)
            if not neighbor:
                continue
            expanded.append(neighbor)
            seen.add(neighbor_id)
            if len(expanded) >= limit:
                return expanded

    for fm in results:
        if fm["id"] in seen:
            continue
        expanded.append(fm)
        seen.add(fm["id"])
        if len(expanded) >= limit:
            break
    return expanded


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
    parser.add_argument("--expand-graph", dest="expand_graph", action="store_true",
                        help="Expand top results with one-hop graph neighbors from graph/graph.json")
    parser.add_argument("--graph-seed-limit", type=int, default=1,
                        help="Number of top results to use as graph expansion seeds")
    args = parser.parse_args()

    pages = load_all_pages()
    pages_by_id = {fm["id"]: fm for fm in pages}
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
    results = [fm for _, fm in scored_results]
    if args.expand_graph:
        results = expand_with_graph(results, pages_by_id, args.limit, args.graph_seed_limit)
    else:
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

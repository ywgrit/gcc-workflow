#!/usr/bin/env python3
"""Build a GCCWiki graph from frontmatter and markdown links.

Usage:
  python3 scripts/build_graph.py
  python3 scripts/build_graph.py --no-html
  python3 scripts/build_graph.py --report
  python3 scripts/build_graph.py --report --save
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import webbrowser
from collections import defaultdict, deque
from datetime import date
from pathlib import Path

import yaml


WIKI_ROOT = Path(__file__).resolve().parent.parent
GRAPH_DIR = WIKI_ROOT / "graph"
GRAPH_JSON = GRAPH_DIR / "graph.json"
GRAPH_HTML = GRAPH_DIR / "graph.html"
GRAPH_REPORT = GRAPH_DIR / "graph-report.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    content = read(path)
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", content, re.DOTALL)
    if not match:
        return {}, content
    try:
        frontmatter = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        frontmatter = {}
    body = content[match.end() :]
    return frontmatter, body


def load_pages() -> list[dict]:
    pages = []
    for md_file in sorted((WIKI_ROOT / "wiki").rglob("*.md")) + sorted((WIKI_ROOT / "sources").rglob("*.md")):
        frontmatter, body = parse_frontmatter(md_file)
        page_id = frontmatter.get("id")
        if not page_id:
            continue
        relpath = md_file.relative_to(WIKI_ROOT).as_posix()
        pages.append(
            {
                "id": page_id,
                "title": frontmatter.get("title", page_id),
                "type": frontmatter.get("type", "unknown"),
                "ir_level": frontmatter.get("ir_level", "n/a"),
                "confidence": frontmatter.get("confidence", "n/a"),
                "tags": frontmatter.get("tags", []) or [],
                "path": relpath,
                "frontmatter": frontmatter,
                "body": body,
            }
        )
    return pages


def resolve_markdown_link(source_path: str, href: str, path_to_id: dict[str, str]) -> str | None:
    if href.startswith(("http://", "https://", "#", "mailto:")):
        return None
    href = href.split("#", 1)[0]
    if not href.endswith(".md"):
        return None
    source_dir = (WIKI_ROOT / source_path).parent
    target = (source_dir / href).resolve()
    try:
        rel = target.relative_to(WIKI_ROOT).as_posix()
    except ValueError:
        return None
    return path_to_id.get(rel)


def add_edge(edges: dict[tuple[str, str, str], dict], src: str, dst: str, edge_type: str, confidence: float) -> None:
    if not src or not dst or src == dst:
        return
    key = (src, dst, edge_type)
    edges[key] = {
        "id": f"{src}->{dst}:{edge_type}",
        "from": src,
        "to": dst,
        "type": edge_type,
        "confidence": confidence,
    }


def add_pair_edge(edges: dict[tuple[str, str, str], dict], a: str, b: str, edge_type: str, confidence: float) -> None:
    """Add one deterministic edge for an undirected structural relationship."""
    src, dst = sorted((a, b))
    add_edge(edges, src, dst, edge_type, confidence)


def add_structural_edges(edges: dict[tuple[str, str, str], dict], pages: list[dict]) -> None:
    """Add low-weight structural edges from shared metadata."""
    by_tag: dict[str, list[str]] = defaultdict(list)
    by_ir: dict[str, list[str]] = defaultdict(list)

    for page in pages:
        page_id = page["id"]
        for tag in page["tags"]:
            by_tag[tag].append(page_id)
        ir_level = page["ir_level"]
        if ir_level and ir_level != "n/a":
            by_ir[ir_level].append(page_id)

    for page_ids in by_tag.values():
        for i, src in enumerate(sorted(set(page_ids))):
            for dst in sorted(set(page_ids))[i + 1 :]:
                add_pair_edge(edges, src, dst, "SAME_TAG", 0.5)

    for page_ids in by_ir.values():
        for i, src in enumerate(sorted(set(page_ids))):
            for dst in sorted(set(page_ids))[i + 1 :]:
                add_pair_edge(edges, src, dst, "SAME_IR", 0.4)


def assign_groups(nodes: list[dict], edges: list[dict]) -> None:
    """Assign deterministic connected-component group IDs to graph nodes."""
    graph = {"nodes": nodes, "edges": edges}
    components = connected_components(adjacency(graph))
    group_by_id = {}
    for group_id, component in enumerate(sorted(components, key=lambda comp: (min(comp), len(comp)))):
        for node_id in component:
            group_by_id[node_id] = group_id
    for node in nodes:
        node["group"] = group_by_id.get(node["id"], -1)


def build_graph_data() -> dict:
    pages = load_pages()
    id_set = {page["id"] for page in pages}
    path_to_id = {page["path"]: page["id"] for page in pages}

    nodes = [
        {
            "id": page["id"],
            "label": page["title"],
            "type": page["type"],
            "ir_level": page["ir_level"],
            "confidence": page["confidence"],
            "tags": page["tags"],
            "path": page["path"],
        }
        for page in pages
    ]

    edges: dict[tuple[str, str, str], dict] = {}
    phantom_refs: dict[str, set[str]] = defaultdict(set)

    for page in pages:
        src = page["id"]
        fm = page["frontmatter"]
        for ref in fm.get("related", []) or []:
            if ref in id_set:
                add_edge(edges, src, ref, "RELATED", 1.0)
            else:
                phantom_refs[ref].add(src)
        for ref in fm.get("sources", []) or []:
            if ref in id_set:
                add_edge(edges, src, ref, "SOURCE", 1.0)
            else:
                phantom_refs[ref].add(src)
        for _label, href in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", page["body"]):
            target_id = resolve_markdown_link(page["path"], href, path_to_id)
            if target_id:
                add_edge(edges, src, target_id, "MARKDOWN", 1.0)

    add_structural_edges(edges, pages)
    edge_list = sorted(edges.values(), key=lambda edge: (edge["from"], edge["to"], edge["type"]))
    assign_groups(nodes, edge_list)

    return {
        "built": date.today().isoformat(),
        "nodes": nodes,
        "edges": edge_list,
        "phantom_refs": [
            {"id": ref, "referenced_by": sorted(sources)}
            for ref, sources in sorted(phantom_refs.items())
            if len(sources) >= 2
        ],
    }


def write_graph_html(graph: dict) -> None:
    data = json.dumps(graph, ensure_ascii=False)
    html = f"""<!doctype html>
<meta charset="utf-8">
<title>GCCWiki Graph</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
html, body {{ height: 100%; margin: 0; font-family: sans-serif; }}
#toolbar {{ padding: 0.75rem 1rem; border-bottom: 1px solid #ddd; }}
#network {{ height: calc(100% - 56px); }}
</style>
<div id="toolbar">
  <strong>GCCWiki Graph</strong>
  <span>Nodes: {len(graph['nodes'])}; Edges: {len(graph['edges'])}; Built: {graph['built']}</span>
</div>
<div id="network"></div>
<script>
const graph = {data};
const typeColors = {{
  component: "#4e79a7",
  pass: "#59a14f",
  technique: "#f28e2b",
  pattern: "#e15759",
  convention: "#b07aa1",
  migration: "#9c755f",
  synthesis: "#edc948",
  source: "#76b7b2",
  unknown: "#bab0ac"
}};
const edgeColors = {{
  RELATED: "#4e79a7",
  SOURCE: "#59a14f",
  MARKDOWN: "#777777",
  SAME_TAG: "#cccccc",
  SAME_IR: "#dddddd",
  INFERRED: "#f28e2b",
  AMBIGUOUS: "#bab0ac"
}};
const nodes = new vis.DataSet(graph.nodes.map(node => ({{
  id: node.id,
  label: node.label || node.id,
  group: node.group,
  title: `<strong>${{node.id}}</strong><br>${{node.type}}<br>${{node.path}}`,
  color: typeColors[node.type] || typeColors.unknown
}})));
const edges = new vis.DataSet(graph.edges.map(edge => ({{
  from: edge.from,
  to: edge.to,
  title: `${{edge.type}} confidence=${{edge.confidence}}`,
  color: {{ color: edgeColors[edge.type] || "#999999" }},
  dashes: edge.type === "SAME_TAG" || edge.type === "SAME_IR" || edge.type === "AMBIGUOUS",
  width: edge.type === "RELATED" || edge.type === "SOURCE" ? 2 : 1
}})));
const network = new vis.Network(
  document.getElementById("network"),
  {{ nodes, edges }},
  {{
    nodes: {{ shape: "dot", size: 12, font: {{ size: 14 }} }},
    edges: {{ arrows: {{ to: {{ enabled: true, scaleFactor: 0.4 }} }}, smooth: false }},
    physics: {{ stabilization: true, barnesHut: {{ gravitationalConstant: -12000, springLength: 120 }} }},
    interaction: {{ hover: true, tooltipDelay: 100 }}
  }}
);
</script>
"""
    GRAPH_HTML.write_text(html, encoding="utf-8")


def adjacency(graph: dict) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for node in graph["nodes"]:
        adj[node["id"]]
    for edge in graph["edges"]:
        adj[edge["from"]].add(edge["to"])
        adj[edge["to"]].add(edge["from"])
    return adj


def connected_components(adj: dict[str, set[str]]) -> list[set[str]]:
    seen = set()
    components = []
    for node in sorted(adj):
        if node in seen:
            continue
        comp = set()
        queue = deque([node])
        seen.add(node)
        while queue:
            cur = queue.popleft()
            comp.add(cur)
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        components.append(comp)
    return components


def find_fragile_bridges(graph: dict, adj: dict[str, set[str]]) -> list[tuple[str, str]]:
    """Find unique undirected edges whose removal disconnects part of the graph."""
    original_components = len(connected_components(adj))
    pair_counts: dict[tuple[str, str], int] = defaultdict(int)
    for edge in graph["edges"]:
        a, b = sorted((edge["from"], edge["to"]))
        pair_counts[(a, b)] += 1

    bridges = []
    for (a, b), count in sorted(pair_counts.items()):
        if count != 1:
            continue
        if b not in adj.get(a, set()):
            continue
        reduced = {node: set(neighbors) for node, neighbors in adj.items()}
        reduced[a].discard(b)
        reduced[b].discard(a)
        if len(connected_components(reduced)) > original_components:
            bridges.append((a, b))
    return bridges


def build_report(graph: dict) -> str:
    adj = adjacency(graph)
    degrees = {node: len(neighbors) for node, neighbors in adj.items()}
    node_count = len(graph["nodes"])
    edge_count = len(graph["edges"])
    orphan_nodes = sorted(node for node, degree in degrees.items() if degree == 0)
    components = connected_components(adj)
    values = list(degrees.values())
    threshold = math.inf
    if len(values) > 1:
        threshold = statistics.mean(values) + 2 * statistics.stdev(values)
    god_nodes = sorted((node, degree) for node, degree in degrees.items() if degree > threshold)
    bridges = find_fragile_bridges(graph, adj)
    isolated_communities = sorted(
        (component for component in components if len(component) > 1),
        key=lambda component: (-len(component), min(component)),
    )[1:]
    link_density = edge_count / node_count if node_count else 0

    lines = [
        f"# GCCWiki Graph Report — {graph['built']}",
        "",
        "## Health Summary",
        "",
        f"- Nodes: {node_count}",
        f"- Edges: {edge_count}",
        f"- Edges/node: {link_density:.2f}",
        f"- Orphan %: {(len(orphan_nodes) / node_count * 100 if node_count else 0):.1f}",
        f"- Connected components: {len(components)}",
        "",
        "## Orphan Nodes",
        "",
    ]
    if orphan_nodes:
        lines.extend(f"- `{node}`" for node in orphan_nodes[:50])
    else:
        lines.append("None.")
    lines.extend(["", "## God Nodes", ""])
    if god_nodes:
        lines.extend(f"- `{node}` degree={degree}" for node, degree in god_nodes)
    else:
        lines.append("None.")
    lines.extend(["", "## Fragile Bridges", ""])
    if bridges:
        lines.extend(f"- `{a}` <-> `{b}`" for a, b in bridges[:50])
    else:
        lines.append("None.")
    lines.extend(["", "## Isolated Communities", ""])
    if isolated_communities:
        for idx, component in enumerate(isolated_communities[:10], 1):
            preview = ", ".join(f"`{node}`" for node in sorted(component)[:8])
            suffix = " ..." if len(component) > 8 else ""
            lines.append(f"- Community {idx}: {len(component)} nodes — {preview}{suffix}")
    else:
        lines.append("None.")
    lines.extend(["", "## Phantom Hubs", ""])
    phantom = graph.get("phantom_refs", [])
    if phantom:
        for item in phantom:
            lines.append(f"- `{item['id']}` referenced by {', '.join(item['referenced_by'])}")
    else:
        lines.append("None.")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build GCCWiki graph data")
    parser.add_argument("--no-html", action="store_true", help="Only write graph.json")
    parser.add_argument("--open", action="store_true", help="Open graph.html after writing it")
    parser.add_argument("--report", action="store_true", help="Print a graph health report")
    parser.add_argument("--save", action="store_true", help="Save report to graph/graph-report.md")
    args = parser.parse_args()

    GRAPH_DIR.mkdir(parents=True, exist_ok=True)
    graph = build_graph_data()
    GRAPH_JSON.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
    if not args.no_html:
        write_graph_html(graph)
        if args.open:
            webbrowser.open(GRAPH_HTML.as_uri())

    print(f"Wrote {GRAPH_JSON.relative_to(WIKI_ROOT)} ({len(graph['nodes'])} nodes, {len(graph['edges'])} edges)")
    if not args.no_html:
        print(f"Wrote {GRAPH_HTML.relative_to(WIKI_ROOT)}")

    if args.report:
        report = build_report(graph)
        print()
        print(report, end="")
        if args.save:
            GRAPH_REPORT.write_text(report, encoding="utf-8")
            print(f"Saved {GRAPH_REPORT.relative_to(WIKI_ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

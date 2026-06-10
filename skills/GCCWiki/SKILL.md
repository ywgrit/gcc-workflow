---
name: GCCWiki
description: Use when researching GCC internals for pass development or bug fixing — GIMPLE/RTL/IPA IRs, pass manager, tree/rtl optimization passes, GCC coding conventions, target hooks, internal APIs, or specific GCC components. Do NOT use for generic C/C++ compiler questions, build system issues, or non-GCC compilers.
argument-hint: "[natural-language-question] | [--tag tree-ssa --type pass] | [page-id]"
allowed-tools: "Bash Read Grep Glob"
---

# GCCWiki — GCC Internals Knowledge Base

Query a structured, cross-referenced knowledge base of GCC internals for compiler pass development and bug fixing — IR forms (GIMPLE/RTL/IPA), optimization passes, internal APIs, coding conventions, and problem-solving patterns.

## When To Use This Skill

Trigger this skill when the user asks about:

- **GIMPLE IR** — SSA form, statement kinds, control flow, PHI nodes, use-def chains
- **RTL IR** — instruction patterns, register allocation, machine descriptions
- **IPA** — inter-procedural analysis, call graph, inlining heuristics
- **Pass development** — pass manager lifecycle, registration in passes.def, gate/execute
- **Optimization passes** — tree-ssa passes (ccp, forwprop, dom, vrp, reassoc, math-opts), RTL passes (combine, fwprop, cse, gcse)
- **Internal APIs** — gimple_stmt_iterator, gimple_build_assign, gsi_replace, update_stmt
- **Coding conventions** — GCC style, ChangeLog format, test naming
- **Debugging GCC** — dump files, debug counters, GDB workflow
- **Bug patterns** — ICE diagnosis, wrong-code narrowing, pass bisection

Do NOT use this skill for:
- Generic C/C++ language questions
- Build system issues (autotools, make)
- Non-GCC compilers (LLVM, Clang)

## How To Query

### Path 1: Direct navigation (preferred for agents)

1. **Start**: Read `index.md` for curated top-level navigation
2. **By pass type**: Read `queries/by-pass-type.md` → find pass category → follow links
3. **By problem**: Read `queries/by-problem.md` → find symptom → follow to pattern pages
4. **By technique**: Read `queries/by-technique.md` → find technique → follow to technique page
5. **By IR level**: Read `queries/by-ir-level.md` → GIMPLE/RTL/IPA → follow to component pages
6. **Deep dive**: From any wiki page, follow `sources:` to raw reference data

### Path 2: Reference material

- `references/primer.md` — topic map: IR forms, pass types, APIs, problem patterns
- `references/schema.md` — frontmatter schema, confidence rules, controlled vocabulary
- `references/examples.md` — worked query patterns

## Output Pattern

When answering from this KB:

1. **Cite specific pages** with IDs (e.g., `pass-ccp`, `technique-gsi-replace`)
2. **Follow `sources:` fields** to trace claims back to GCC internals manual or source files
3. **Respect confidence levels** — `verified` > `source-reported` > `inferred`
4. **Include code patterns** from wiki pages when they exist — pass/technique pages carry compilable snippets
5. **Reference GCC source paths** (e.g., `gcc/tree-ssa-ccp.cc`) for further reading

## Knowledge Base Contents

- **Wiki synthesis pages** — passes, techniques, patterns, conventions, migration guides
- **Controlled vocabulary** — tags in `data/tags.yaml`
- **Cross-referenced** — every page links to related pages and sources

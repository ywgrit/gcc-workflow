#!/usr/bin/env python3
"""Verify that a workflow task preserves GCC evidence through Humanize.

This is a repository-level guard. It does not judge whether a GCC design is
correct; it checks that the draft, generated plan, and Humanize loop artifacts
keep using GCCWiki and gcc-skill as concrete inputs instead of drifting into a
generic implementation plan.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GCCWIKI = ROOT / "skills" / "gccwiki"
GCC_SKILL = ROOT / "skills" / "gcc-skill"


DRAFT_SECTIONS = [
    "## Design",
    "### Pattern Recognition Strategy",
    "### Transformation Legality Checks",
    "### IR and Data-Flow Invariants",
    "### Pass Ordering",
    "### GCC Context to Refresh During Humanize",
    "### Humanize Handoff",
    "## Implementation Plan",
    "### Files to create/modify",
    "### Key GCC APIs",
    "### Testing Strategy",
    "## Non-Blocking Follow-Ups",
    "## Open Questions",
]

PLAN_SECTIONS = [
    "## Goal Description",
    "## Acceptance Criteria",
    "## Positive Tests",
    "## Negative Tests",
    "## Path Boundaries",
]

GCC_SPECIFIC_TOPICS = {
    "existing coverage": [r"\bmatch\.pd\b", r"\bexisting pass", r"\bexisting coverage"],
    "legality": [r"\blegality\b", r"\bside effects?\b", r"\bvolatile\b", r"\boverflow\b"],
    "IR/data-flow": [r"\bIR\b", r"\bdata-flow\b", r"\bSSA\b", r"\bTODO_update_ssa\b", r"\bupdate_stmt\b"],
    "pass ordering": [r"\bpass ordering\b", r"\binsertion\b", r"\banchor pass\b"],
    "dump evidence": [r"\bdump\b", r"\b-fdump-", r"\bcompare_gimple_dumps\.py\b"],
    "tests": [r"\btests?\b", r"\bpositive\b", r"\bnegative\b", r"\bverification\b", r"\bdump evidence\b"],
}

GCC_SKILL_PATTERNS = [
    r"\bgcc-skill\b",
    r"skills/gcc-skill",
    r"reference/[A-Za-z0-9_.-]+\.md",
    r"helpers/[A-Za-z0-9_.-]+\.(?:sh|py)",
    r"verify-pass\.sh",
]

GCCWIKI_CONTEXT_PATTERNS = [
    r"\bGCCWiki\b",
    r"skills/gccwiki",
    r"(?<![A-Za-z0-9_./-])(?:wiki|sources)/[A-Za-z0-9_./-]+\.md(?![A-Za-z0-9_./-])",
    r"(?<![A-Za-z0-9_./-])(?:technique|pass|component|convention|pattern|migration|source)-[A-Za-z0-9_.-]+(?![A-Za-z0-9_./-])",
]

RLCR_TERMINAL_FILES = [
    "complete-state.md",
    "finalize-summary.md",
    "cancel-state.md",
    "maxiter-state.md",
]

RLCR_TERMINAL_STATE_FILES = [
    "complete-state.md",
    "cancel-state.md",
    "maxiter-state.md",
]


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"failed to read {path}: {exc}") from exc


def load_wiki_ids() -> set[str]:
    refs: set[str] = set()
    for page_root in (GCCWIKI / "wiki", GCCWIKI / "sources"):
        if not page_root.is_dir():
            continue
        for md_file in page_root.rglob("*.md"):
            text = read(md_file)
            match = re.search(r"^id:\s*([A-Za-z0-9_.-]+)\s*$", text, re.MULTILINE)
            if match:
                page_id = match.group(1)
                refs.add(page_id)
                if page_root.name == "sources" and not page_id.startswith("source-"):
                    refs.add(f"source-{page_id}")
            rel_path = md_file.relative_to(GCCWIKI).as_posix()
            refs.add(rel_path)
            refs.add(f"skills/gccwiki/{rel_path}")
    return refs


def load_gcc_skill_refs() -> set[str]:
    refs: set[str] = set()
    for pattern in ("reference/*.md", "helpers/*.sh", "helpers/*.py"):
        for file in GCC_SKILL.glob(pattern):
            rel_path = file.relative_to(GCC_SKILL).as_posix()
            refs.add(rel_path)
            refs.add(f"skills/gcc-skill/{rel_path}")
    verify_pass = ROOT / "scripts" / "verify-pass.sh"
    if verify_pass.is_file():
        refs.add("scripts/verify-pass.sh")
        refs.add("verify-pass.sh")
    return refs


def find_known_refs(text: str, known_refs: set[str]) -> set[str]:
    return {
        ref for ref in known_refs
        if re.search(rf"(?<![A-Za-z0-9_./-]){re.escape(ref)}(?=$|[\s`'\"\]),;:!?]|[.](?:$|[\s`'\"\]),;:!?]))", text)
    }


def find_wiki_refs(text: str, wiki_ids: set[str]) -> set[str]:
    return find_known_refs(text, wiki_ids)


def find_gcc_skill_refs(text: str, skill_refs: set[str]) -> set[str]:
    return find_known_refs(text, skill_refs)


def count_pattern_refs(text: str, patterns: list[str]) -> int:
    refs: set[str] = set()
    for pattern in patterns:
        refs.update(match.group(0).lower() for match in re.finditer(pattern, text, re.IGNORECASE))
    return len(refs)


def has_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


def is_no_pass_result(text: str) -> bool:
    return has_any(
        text,
        [
            r"\bno-pass\b",
            r"\bno-code\b",
            r"\bno new pass\b",
            r"\bcurrent GCC already handles\b",
            r"\bexisting coverage is sufficient\b",
        ],
    )


def is_terminal_no_pass_result(text: str) -> bool:
    return is_no_pass_result(text) and has_any(
        text,
        [
            r"\bno GCC implementation files (?:were|should be) (?:modified|changed)\b",
            r"\bno required GCC source changes\b",
            r"\bno implementation patch\b",
            r"\bstop without a patch\b",
        ],
    )


HANDOFF_REVIEW_BASE_PATTERNS = [
    r"\breview base\s*:\s*`?\s*(?:base_commit|base_branch)\s*[:=]\s*([A-Za-z0-9_./:-]+)",
    r"\breview base\s*:\s*`?\s*(?:branch|commit|ref)\s+`?([A-Za-z0-9_./:-]+)",
    r"\buse (?:branch|commit|ref)\s+`?([A-Za-z0-9_./:-]+)`?\s+as (?:the )?(?:Humanize )?review base",
    r"\b(?:Humanize )?review base (?:is|should be|uses?) (?:branch|commit|ref)\s+`?([A-Za-z0-9_./:-]+)",
    r"\breview base\s*:\s*`?([A-Za-z0-9_./:-]+)",
]

STATE_REVIEW_BASE_PATTERNS = [
    *HANDOFF_REVIEW_BASE_PATTERNS,
    r"\bbase_branch\s*[:=]\s*`?([A-Za-z0-9_./:-]+)",
    r"\bbase_commit\s*[:=]\s*`?([A-Za-z0-9_./:-]+)",
    r"\bbase branch\s*:\s*`?([A-Za-z0-9_./:-]+)",
    r"\bbase commit\s*:\s*`?([A-Za-z0-9_./:-]+)",
]

CURRENT_HEAD_PATTERNS = [
    r"\bcurrent(?: worktree)? (?:HEAD|head|commit)\s*[:=]\s*`?([A-Za-z0-9_./:-]+)",
    r"\bhead_commit\s*[:=]\s*`?([A-Za-z0-9_./:-]+)",
]


def clean_token(token: str) -> str:
    return token.strip("`'\".,;)")


def is_placeholder_base(value: str) -> bool:
    return clean_token(value).lower() in {
        "base_commit",
        "base_commit:",
        "base_branch",
        "base_branch:",
        "later",
        "none",
        "tbd",
        "todo",
        "unknown",
    }


def is_hex_sha(value: str) -> bool:
    return bool(re.fullmatch(r"[0-9a-fA-F]{7,40}", value))


def values_match(left: str, right: str) -> bool:
    left = clean_token(left)
    right = clean_token(right)
    if is_hex_sha(left) and is_hex_sha(right):
        left_lower = left.lower()
        right_lower = right.lower()
        return left_lower.startswith(right_lower) or right_lower.startswith(left_lower)
    return left == right


def values_overlap(left_values: set[str], right_values: set[str]) -> bool:
    return any(values_match(left, right) for left in left_values for right in right_values)


DISALLOWED_REVIEW_BASE_RESOLUTION_REFS = {"master", "main"}


def parse_review_base_resolutions(values: list[str]) -> dict[str, set[str]]:
    resolutions: dict[str, set[str]] = {}
    for value in values:
        for item in value.split(","):
            if not item.strip() or "=" not in item:
                continue
            name, resolved = item.split("=", 1)
            name = clean_token(name.strip())
            resolved = clean_token(resolved.strip())
            if name and resolved:
                resolutions.setdefault(name, set()).add(resolved)
    return resolutions


def expanded_review_base_values(review_bases: set[str], resolutions: dict[str, set[str]]) -> set[str]:
    expanded = set(review_bases)
    for review_base in review_bases:
        if review_base in DISALLOWED_REVIEW_BASE_RESOLUTION_REFS:
            continue
        expanded.update(resolutions.get(review_base, set()))
    return expanded


def is_negated_review_base_match(text: str, match_start: int) -> bool:
    prefix = text[max(0, match_start - 80) : match_start]
    return has_any(
        prefix,
        [
            r"\bdo not use\s+$",
            r"\bdo not\s+$",
            r"\bdon't use\s+$",
            r"\bdon't\s+$",
            r"\bnever use\s+$",
            r"\bnever\s+$",
            r"\b(?:must|should) not\s+$",
            r"\bnot\s+$",
        ],
    )


def extract_pattern_values(text: str, patterns: list[str], *, ignore_negated_review_base: bool = False) -> set[str]:
    values: set[str] = set()
    chunks = semantic_chunks(text) if ignore_negated_review_base else [text]
    for chunk in chunks:
        for pattern in patterns:
            for match in re.finditer(pattern, chunk, re.IGNORECASE):
                if ignore_negated_review_base and is_negated_review_base_match(chunk, match.start()):
                    continue
                values.add(clean_token(match.group(1)))
    return {value for value in values if value and not is_placeholder_base(value)}


def extract_review_base_values(text: str) -> set[str]:
    return extract_pattern_values(text, HANDOFF_REVIEW_BASE_PATTERNS, ignore_negated_review_base=True)


def extract_state_review_base_values(text: str) -> set[str]:
    return extract_pattern_values(text, STATE_REVIEW_BASE_PATTERNS)


def extract_current_head_values(text: str) -> set[str]:
    return extract_pattern_values(text, CURRENT_HEAD_PATTERNS)


def flatten_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def semantic_chunks(text: str) -> list[str]:
    chunks: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        flattened = flatten_whitespace(paragraph)
        chunks.extend(chunk.strip() for chunk in re.split(r"(?<=[.!?。])\s+", flattened) if chunk.strip())
    return chunks


def stale_round_refresh_claim(text: str, current_round: int | None) -> bool:
    pattern = re.compile(
        r"\b(?:read|queried|refreshed|re-opened|reopened|revisited|loaded|consulted|used)\b.*\b(?:in|during|from) round ([0-9]+)\b",
        re.IGNORECASE,
    )
    for chunk in semantic_chunks(text):
        if has_any(chunk, [r"\bthis round\b"]):
            continue
        for match in pattern.finditer(chunk):
            if current_round is None or int(match.group(1)) != current_round:
                return True
    return False


def has_refresh_for_source(text: str, source_patterns: list[str]) -> bool:
    refresh_patterns = [r"\b(?:refreshed|re-opened|reopened|revisited|read|queried|query|loaded|reloaded|consulted)\b"]
    return any(
        has_any(chunk, refresh_patterns) and has_any(chunk, source_patterns)
        for chunk in semantic_chunks(text)
    )


def has_refresh_for_gcc_skill(text: str, skill_refs: set[str]) -> bool:
    refresh_patterns = [r"\b(?:refreshed|re-opened|reopened|revisited|read|queried|query|loaded|reloaded|consulted)\b"]
    return any(
        has_any(chunk, refresh_patterns) and bool(find_gcc_skill_refs(chunk, skill_refs))
        for chunk in semantic_chunks(text)
    )


def has_general_round_refresh(text: str) -> bool:
    return any(
        has_any(chunk, [r"\bthis round\b", r"\bevery\b.*\bround\b", r"\beach\b.*\bround\b"])
        and has_any(chunk, [r"\b(?:refreshed|re-opened|reopened|revisited|read|queried|query|loaded|reloaded|consulted)\b"])
        for chunk in semantic_chunks(text)
    )


def has_per_round_refresh(
    text: str,
    wiki_refs: set[str],
    skill_refs: set[str],
    current_round: int | None = None,
) -> bool:
    flattened = flatten_whitespace(text)
    if not (find_wiki_refs(text, wiki_refs) and find_gcc_skill_refs(text, skill_refs)):
        return False
    if has_any(
        flattened,
        [
            r"\bthis round\b.*\bfrom memory\b",
            r"\bimplemented from memory\b",
            r"\bdid not refresh\b",
            r"\bdidn't refresh\b",
            r"\bskipped? (?:the )?refresh\b",
            r"\bwithout (?:a )?refresh\b",
            r"\bused memory instead\b",
            r"\bremembered notes?\b",
            r"\bfrom remembered\b",
        ],
    ):
        return False
    if stale_round_refresh_claim(flattened, current_round):
        return False
    if has_refresh_for_source(text, GCCWIKI_CONTEXT_PATTERNS) and has_refresh_for_gcc_skill(text, skill_refs):
        return True
    if has_general_round_refresh(text) and find_wiki_refs(text, wiki_refs) and find_gcc_skill_refs(text, skill_refs):
        return True
    if has_any(flattened, [r"\bnext round\b", r"\bwill (?:use|refresh|re-open|revisit|read|query|consult)\b", r"\bin the next step\b"]):
        return False
    return False


def has_plan_per_round_refresh(text: str, skill_refs: set[str]) -> bool:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.strip() or line.strip().startswith("#"):
            continue
        evidence_lines = [line]
        instruction_block_lines = [line]
        for next_line in lines[index + 1 :]:
            stripped = next_line.strip()
            if not stripped or stripped.startswith("#"):
                break
            instruction_block_lines.append(next_line)
        blank_count = 0
        for next_line in lines[index + 1 :]:
            stripped = next_line.strip()
            if stripped.startswith("#"):
                break
            if not stripped:
                blank_count += 1
                if blank_count > 1:
                    break
                continue
            blank_count = 0
            evidence_lines.append(next_line)
        evidence_window = flatten_whitespace("\n".join(evidence_lines))
        instruction_block = flatten_whitespace("\n".join(instruction_block_lines))
        attached_evidence = flatten_whitespace("\n".join(evidence_lines[len(instruction_block_lines) :]))
        has_instruction = any(
            has_any(
                chunk,
                [
                    r"\b(?:every|each|before each|before every)\b.*\bround\b",
                    r"\bimplementation and review rounds?\b",
                    r"\bimplementation/review rounds?\b",
                    r"\brounds? start(?:s)? by\b",
                ],
            )
            and has_any(chunk, [r"\b(?:re-open|reopening|revisit|refresh|reload|read|consult|consulting|consulted)\b"])
            and not has_any(chunk, [r"\bdo not\b", r"\bdon't\b", r"\bwithout\b", r"\bskip(?:s|ped|ping)?\b"])
            for chunk in semantic_chunks(evidence_window)
        )
        if not has_instruction:
            continue
        instruction_names_sources = (
            has_any(instruction_block, GCCWIKI_CONTEXT_PATTERNS)
            and (has_any(instruction_block, [r"\bgcc-skill\b"]) or bool(find_gcc_skill_refs(instruction_block, skill_refs)))
            and bool(find_gcc_skill_refs(evidence_window, skill_refs))
        )
        attached_refreshes_sources = (
            has_any(attached_evidence, [r"\b(?:refresh list|context to refresh|references to re-open|re-open|revisit|refresh|reload|read|query)\b"])
            and has_any(attached_evidence, GCCWIKI_CONTEXT_PATTERNS)
            and bool(find_gcc_skill_refs(attached_evidence, skill_refs))
        )
        if (
            has_any(evidence_window, GCCWIKI_CONTEXT_PATTERNS)
            and find_gcc_skill_refs(evidence_window, skill_refs)
            and (instruction_names_sources or attached_refreshes_sources)
        ):
            return True
    return False


def validate_draft(text: str, wiki_ids: set[str], skill_refs: set[str], errors: list[str]) -> set[str]:
    for section in DRAFT_SECTIONS:
        if section not in text:
            errors.append(f"draft missing required section: {section}")

    wiki_refs = find_wiki_refs(text, wiki_ids)
    if len(wiki_refs) < 3:
        errors.append("draft must cite at least 3 GCCWiki pages")

    if len(find_gcc_skill_refs(text, skill_refs)) < 2:
        errors.append("draft must cite at least 2 gcc-skill references or helpers")

    for topic, patterns in GCC_SPECIFIC_TOPICS.items():
        if not has_any(text, patterns):
            errors.append(f"draft missing GCC-specific topic: {topic}")

    return wiki_refs


def validate_plan(text: str, draft_wiki_refs: set[str], wiki_ids: set[str], skill_refs: set[str], errors: list[str]) -> None:
    for section in PLAN_SECTIONS:
        if section not in text:
            errors.append(f"plan missing required section: {section}")

    if not re.search(r"\bAC-\d+\b", text):
        errors.append("plan acceptance criteria must use AC-N identifiers")

    plan_wiki_refs = find_wiki_refs(text, wiki_ids)
    if len(plan_wiki_refs) < 2 or not (plan_wiki_refs & draft_wiki_refs):
        errors.append("plan must carry GCCWiki evidence from the draft")

    if len(find_gcc_skill_refs(text, skill_refs)) < 2:
        errors.append("plan must carry gcc-skill evidence from the draft")

    ordering_terms = [r"\bbefore implementation\b", r"\bbefore code changes\b", r"\bresearch\b", r"\bevidence\b"]
    if not has_any(text, ordering_terms):
        errors.append("plan must require GCC evidence before implementation")

    if not has_plan_per_round_refresh(text, skill_refs):
        errors.append("plan must require per-round GCC context refresh")


def select_humanize_scope(path: Path) -> Path:
    rlcr_root = path / "rlcr"
    if rlcr_root.is_dir():
        runs = sort_rlcr_runs(
            child for child in rlcr_root.iterdir()
            if child.is_dir() and any(child.rglob("*.md"))
        )
        terminal_runs = [
            run for run in runs
            if any((run / marker).is_file() for marker in RLCR_TERMINAL_FILES)
        ]
        if terminal_runs:
            return terminal_runs[-1]
        if runs:
            return runs[-1]
    return path


def parse_rlcr_timestamp(path: Path) -> datetime:
    for fmt in ("%Y-%m-%d_%H-%M-%S", "%Y%m%d-%H%M%S"):
        try:
            return datetime.strptime(path.name, fmt)
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime)


def sort_rlcr_runs(runs) -> list[Path]:
    return sorted(runs, key=lambda run: (parse_rlcr_timestamp(run), run.name))


def round_summary_number(path: Path) -> int:
    match = re.search(r"round-(\d+)-summary\.md$", path.name)
    if not match:
        return -1
    return int(match.group(1))


def is_scope_terminal_no_pass(scope: Path) -> bool:
    terminal_files = [scope / marker for marker in RLCR_TERMINAL_FILES]
    existing_terminal_files = [file for file in terminal_files if file.is_file()]
    if not existing_terminal_files:
        return False
    if any(is_terminal_no_pass_result(read(file)) for file in existing_terminal_files):
        return True

    summaries = sorted(
        (file for file in scope.rglob("round-*-summary.md") if file.is_file()),
        key=lambda file: (round_summary_number(file), file.name),
    )
    return bool(summaries) and is_terminal_no_pass_result(read(summaries[-1]))


def extract_humanize_actual_review_bases(path: Path) -> set[str]:
    if not path.exists():
        return set()

    scope = select_humanize_scope(path)
    terminal_combined = "\n\n".join(
        read(scope / marker) for marker in RLCR_TERMINAL_STATE_FILES if (scope / marker).is_file()
    )
    terminal_bases = extract_state_review_base_values(terminal_combined)
    if terminal_bases:
        return terminal_bases

    state_file = scope / "state.md"
    if state_file.is_file():
        return extract_state_review_base_values(read(state_file))
    return set()


def validate_humanize_dir(path: Path, wiki_refs: set[str], skill_refs: set[str], errors: list[str]) -> str:
    if not path.exists():
        errors.append(f"humanize directory does not exist: {path}")
        return ""

    scope = select_humanize_scope(path)
    md_files = sorted(file for file in scope.rglob("*.md") if file.is_file())
    if not md_files:
        errors.append("humanize directory must contain markdown artifacts")
        return ""

    combined = "\n\n".join(read(file) for file in md_files)
    names = {file.name for file in md_files}

    if "goal-tracker.md" not in names:
        errors.append("humanize artifacts must include goal-tracker.md")

    if not has_any(combined, GCCWIKI_CONTEXT_PATTERNS):
        errors.append("humanize artifacts must mention GCCWiki")

    if len(find_gcc_skill_refs(combined, skill_refs)) < 2:
        errors.append("humanize artifacts must mention gcc-skill references")

    if not re.search(r"\bAC-\d+\b", combined):
        errors.append("humanize artifacts must track AC-N acceptance criteria")

    if not is_scope_terminal_no_pass(scope) and not has_any(combined, [r"\bcompare_gimple_dumps\.py\b", r"\bfind_first_divergence\.sh\b", r"\bverify-pass\.sh\b"]):
        errors.append("humanize artifacts must preserve GCC verification helper usage")

    for summary in sorted(scope.rglob("round-*-summary.md")):
        if round_summary_number(summary) == 0:
            continue
        summary_text = read(summary)
        if not has_per_round_refresh(summary_text, wiki_refs, skill_refs, round_summary_number(summary)):
            errors.append(
                f"round summary missing per-round GCC context refresh: {summary.relative_to(path)}"
            )

    return combined


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, type=Path, help="Task description markdown")
    parser.add_argument("--draft", required=True, type=Path, help="Generated docs/draft.md")
    parser.add_argument("--plan", required=True, type=Path, help="Humanize generated plan.md")
    parser.add_argument("--humanize-dir", type=Path, help="Optional .humanize directory to validate")
    parser.add_argument(
        "--current-head",
        action="append",
        default=[],
        help="Current worktree HEAD commit to reject as a Humanize review base",
    )
    parser.add_argument(
        "--review-base-resolution",
        action="append",
        default=[],
        metavar="REF=SHA",
        help="Allowed resolved review base mapping, for example trunk=<base sha>",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    errors: list[str] = []
    wiki_ids = load_wiki_ids()
    skill_refs = load_gcc_skill_refs()

    task_text = read(args.task)
    draft_text = read(args.draft)
    plan_text = read(args.plan)

    if not task_text.strip():
        errors.append("task description is empty")

    draft_wiki_refs = validate_draft(draft_text, wiki_ids, skill_refs, errors)
    validate_plan(plan_text, draft_wiki_refs, wiki_ids, skill_refs, errors)

    if args.humanize_dir:
        validate_humanize_dir(args.humanize_dir, wiki_ids, skill_refs, errors)

    handoff_text = "\n\n".join([draft_text, plan_text])
    review_bases = extract_review_base_values(handoff_text)
    current_heads = set(args.current_head)
    if env_current_head := os.environ.get("GCC_WORKFLOW_CURRENT_HEAD"):
        current_heads.add(env_current_head)
    current_heads.update(extract_current_head_values(handoff_text))
    resolution_values = list(args.review_base_resolution)
    if env_resolutions := os.environ.get("GCC_WORKFLOW_REVIEW_BASE_RESOLUTIONS"):
        resolution_values.append(env_resolutions)
    review_base_resolutions = parse_review_base_resolutions(resolution_values)

    expanded_review_bases = expanded_review_base_values(review_bases, review_base_resolutions)

    if not review_bases:
        errors.append("workflow must record a Humanize review base in draft or plan")
    elif values_overlap(expanded_review_bases, {clean_token(head) for head in current_heads if head}):
        errors.append("workflow must record a Humanize review base before the current HEAD")

    humanize_bases = extract_humanize_actual_review_bases(args.humanize_dir) if args.humanize_dir else set()
    expanded_humanize_bases = expanded_review_base_values(humanize_bases, review_base_resolutions)
    if args.humanize_dir and not humanize_bases:
        errors.append("humanize artifacts must record the actual Humanize review base")
    if (
        humanize_bases
        and review_bases
        and not values_overlap(expanded_humanize_bases, expanded_review_bases)
    ):
        errors.append("humanize artifacts must use the recorded Humanize review base")

    if errors:
        print("FAIL workflow task")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS workflow task")
    print(f"- draft GCCWiki refs: {len(draft_wiki_refs)}")
    print(f"- draft gcc-skill refs: {len(find_gcc_skill_refs(draft_text, skill_refs))}")
    print(f"- plan GCCWiki refs: {len(find_wiki_refs(plan_text, wiki_ids))}")
    if args.humanize_dir:
        print(f"- humanize artifacts: {len(list(args.humanize_dir.rglob('*.md')))} markdown files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Normalize and categorize the private Gerrit review corpus."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.export_gerrit_reviews import atomic_write_json


ACKNOWLEDGEMENT_PATTERNS = [
    re.compile(r"^https?://\S+$", re.IGNORECASE),
    re.compile(
        r"^(?:done|fixed|updated|removed|added|ok|okay|thanks?|"
        r"已改(?:正|动|为)?|已修改|已更新|已添加|已去除|已删除|已修复|已解决|"
        r"了解(?:了)?|同意|谢谢)[。.!！ ]*$",
        re.IGNORECASE,
    ),
]

AUTOMATION_PATTERN = re.compile(
    r"(?:^|[-_.])(bot|ci|jenkins|zuul|autoinfra)(?:$|[-_.])", re.IGNORECASE
)

PROCEDURAL_MESSAGE_PATTERNS = [
    re.compile(r"^Patch Set \d+:\s*\(\d+ comments?\)\s*$", re.IGNORECASE),
    re.compile(
        r"^Patch Set \d+:\s*"
        r"(?:(?:[A-Za-z][A-Za-z0-9_-]*[+-]\d|-[A-Za-z][A-Za-z0-9_-]*)\s*)+"
        r"(?:\s+This commit is available for submit.*)?$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^Patch Set \d+:.*(?:Jira ID or DCN review missing|"
        r"Need someone code review|Need at least \d+ people code review|"
        r"Pre Check-In missing|Commit-msg check failed|Still missing review by|"
        r"CR_plus_[12]).*$",
        re.IGNORECASE | re.DOTALL,
    ),
    re.compile(r"^(?:Change has been successfully merged|Uploaded patch set)\b", re.IGNORECASE),
]

CATEGORY_PATTERNS: dict[str, tuple[re.Pattern[str], ...]] = {
    "reuse_redundancy": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"复用",
            r"(?:已有|现有|公用|公共).{0,16}(?:接口|函数|实现|helper|api)",
            r"(?:接口|函数|判断|条件).{0,8}(?:多余|冗余|不需要)",
            r"直接(?:替换|调用|使用)",
            r"(?:相同|一样|重复|类似).{0,20}(?:代码|逻辑|实现)",
            r"(?:放到?|提取|抽取).{0,16}(?:helper|函数)",
            r"(?:可以|建议|最好).{0,16}(?:换成|替换|改用|调用)",
            r"(?:可以|建议|最好).{0,16}使用.{0,16}(?:已有|现有|公用|GCC|gcc).{0,16}(?:接口|函数|宏|helper)",
            r"(?:参数|变量|函数|代码).{0,16}(?:没有使用|未使用|可以去掉|可以删除)",
            r"(?:没有使用|未使用).{0,12}(?:去掉|删除)",
            r"existing (?:api|helper|function|implementation)",
            r"(?:reuse|redundan|duplicat|unnecessary wrapper)",
        ]
    ),
    "correctness_legality": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"\b(?:ssa|cfg|phi|vdef|vuse|alias|dominat|postdominat|eh)\b",
            r"virtual\s+phi",
            r"(?:合法|正确性|副作用|溢出|越界|陷阱|trap|volatile|side effect)",
            r"(?:会不会|是否可能|需要考虑|还要考虑)",
            r"(?:不一定|未必|不保证)",
            r"(?:没有|未).{0,8}(?:释放|free|delete)",
            r"(?:需要|应该).{0,8}(?:释放|free|delete)",
            r"(?:wrong[- ]code|ice|undefined behavior|\bub\b)",
        ]
    ),
    "architecture_scope": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?:前置|单独|独立).{0,8}(?:patch|提交|commit)",
            r"(?:拆分|拆成|split).{0,12}(?:patch|commit|change)",
            r"(?:pass placement|pass ordering|插入位置|放在.{0,8}pass)",
            r"(?:target[- ]specific|平台相关|平台无关|后端|前端)",
            r"belongs in this patch",
        ]
    ),
    "tests": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?:测试|用例|正向|反向|回归|覆盖)",
            r"\b(?:test(?:case|suite)?|dg-(?:do|options|final)|scan-tree-dump)\b",
        ]
    ),
    "performance": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?:性能|开销|代价模型|编译时间|启发式|阈值)",
            r"\b(?:performance|compile[- ]time|cost model|benchmark|profile|spec20\d\d)\b",
        ]
    ),
    "style": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"\b(?:nit|formatting|indent|typo|spelling)\b",
            r"(?:格式|缩进|命名|空格|注释|拼写|大写|小写|超过\s*80\s*列|80列)",
            r"(?:line.{0,4}(?:too long|length)|trailing whitespace)",
        ]
    ),
    "documentation_commit": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?:commit (?:log|message)|提交信息|提交描述|change[- ]?log)",
            r"(?:文档|说明|描述|注释).{0,8}(?:补充|添加|解释|不清楚)",
            r"(?:document|documentation|explain why)",
        ]
    ),
    "resource_lifetime": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?<![A-Za-z0-9_])(?:free|delete)\s*(?:\(|\b)",
            r"(?:释放|回收|内存泄漏|memory leak|double free|RAII|析构)",
            r"(?:new出来|分配).{0,16}(?:数据|内存|对象).{0,12}(?:回收|释放)",
        ]
    ),
    "interface_design": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?:全局变量|global variable).{0,16}(?<![A-Za-z0-9_])static(?![A-Za-z0-9_])",
            r"(?:暴露|导出|public).{0,12}(?:接口|函数|api)",
            r"(?:参数过多|too many (?:arguments|parameters)).{0,20}(?:封装|struct|class)?",
            r"(?:放|声明).{0,12}(?:头文件|header)",
            r"(?:返回类型|返回值|return type).{0,16}(?:bool|void|unsigned|int|TODO)",
        ]
    ),
    "diagnostics": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"(?<![A-Za-z0-9_])(?:dump|opt(?:imized)?|miss(?:ed)?|warning|diagnostic|hclog)(?![A-Za-z0-9_])",
            r"(?:日志|打印|输出).{0,16}(?:信息|label|标签|dump|opt|miss|warning)",
        ]
    ),
    "build_configuration": tuple(
        re.compile(pattern, re.IGNORECASE)
        for pattern in [
            r"\b(?:cmake|makefile|configure|build script|install path|requirements\.txt)\b",
            r"(?:构建脚本|安装路径|编译选项|配置文件|环境变量)",
        ]
    ),
}


def author_key(author: object) -> str:
    if not isinstance(author, dict):
        return ""
    for key in ("_account_id", "username", "email", "name"):
        value = author.get(key)
        if value not in (None, ""):
            return str(value)
    return ""


def is_acknowledgement(message: str) -> bool:
    stripped = message.strip()
    return not stripped or any(pattern.fullmatch(stripped) for pattern in ACKNOWLEDGEMENT_PATTERNS)


def is_automated(record: dict[str, Any]) -> bool:
    if record.get("kind") == "robot_inline" or record.get("robot_id"):
        return True
    tag = str(record.get("tag") or "")
    if tag.startswith("autogenerated:"):
        return True
    author = record.get("author")
    if isinstance(author, dict):
        identity = " ".join(
            str(author.get(key) or "") for key in ("username", "email", "name")
        )
        return bool(AUTOMATION_PATTERN.search(identity))
    return False


def classify_message(message: str) -> list[str]:
    return [
        category
        for category, patterns in CATEGORY_PATTERNS.items()
        if any(pattern.search(message) for pattern in patterns)
    ]


def classify_record_categories(message: str, file_name: str) -> list[str]:
    categories = classify_message(message)
    normalized_file = file_name.lower()
    contextual: list[str] = []
    if "testsuite/" in normalized_file:
        contextual.append("tests")
    if normalized_file in {"/commit_msg", "/change_message"}:
        contextual.append("documentation_commit")
    if (
        normalized_file.startswith("build-script/")
        or normalized_file.endswith(("cmakelists.txt", "makefile", "makefile.in"))
        or normalized_file.endswith((".cmake", ".sh"))
    ):
        contextual.append("build_configuration")
    for category in contextual:
        if category not in categories:
            categories.append(category)
    return categories


def is_procedural_message(record: dict[str, Any], message: str) -> bool:
    return bool(
        record.get("kind") == "change_message"
        and any(pattern.match(message.strip()) for pattern in PROCEDURAL_MESSAGE_PATTERNS)
    )


def finalize_record(record: dict[str, Any]) -> dict[str, Any]:
    message = str(record.get("message") or "")
    record["author_key"] = author_key(record.get("author"))
    record["is_acknowledgement"] = is_acknowledgement(message)
    record["is_automated"] = is_automated(record)
    record["is_procedural"] = is_procedural_message(record, message)
    record["is_substantive"] = bool(
        message.strip()
        and not record["is_acknowledgement"]
        and not record["is_automated"]
        and not record["is_procedural"]
        and record["kind"] in {"human_inline", "change_message"}
    )
    record["categories"] = (
        classify_record_categories(message, str(record.get("file") or ""))
        if record["is_substantive"]
        else []
    )
    return record


def normalize_bundle(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    change = bundle.get("change", {})
    common = {
        "project": change.get("project"),
        "change_number": change.get("_number"),
        "branch": change.get("branch"),
        "status": change.get("status"),
        "subject": change.get("subject"),
        "change_updated": change.get("updated"),
    }
    records: list[dict[str, Any]] = []

    comments = bundle.get("comments", {})
    if isinstance(comments, dict):
        for file_name, items in comments.items():
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                record = {
                    **common,
                    **item,
                    "kind": "human_inline",
                    "file": file_name,
                    "is_root": not bool(item.get("in_reply_to")),
                }
                records.append(finalize_record(record))

    robot_comments = bundle.get("robot_comments", {})
    if isinstance(robot_comments, dict):
        for file_name, items in robot_comments.items():
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                record = {
                    **common,
                    **item,
                    "kind": "robot_inline",
                    "file": file_name,
                    "is_root": not bool(item.get("in_reply_to")),
                }
                records.append(finalize_record(record))

    detail = bundle.get("detail", {})
    messages = detail.get("messages", []) if isinstance(detail, dict) else []
    if isinstance(messages, list):
        for index, item in enumerate(messages):
            if not isinstance(item, dict):
                continue
            record = {
                **common,
                **item,
                "id": item.get("id") or f"change-message-{change.get('_number')}-{index}",
                "kind": "change_message",
                "file": "/CHANGE_MESSAGE",
                "patch_set": item.get("_revision_number"),
                "updated": item.get("date"),
                "is_root": True,
            }
            records.append(finalize_record(record))

    return records


def build_threads(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    inline = {
        str(record["id"]): record
        for record in records
        if record.get("kind") == "human_inline" and record.get("id")
    }
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record_id, record in inline.items():
        root_id = record_id
        parent = record.get("in_reply_to")
        visited = {record_id}
        while parent and str(parent) in inline and str(parent) not in visited:
            root_id = str(parent)
            visited.add(root_id)
            parent = inline[root_id].get("in_reply_to")
        groups[root_id].append(record)

    threads: list[dict[str, Any]] = []
    for root_id, comments in groups.items():
        comments.sort(key=lambda record: (str(record.get("updated") or ""), str(record["id"])))
        root = inline[root_id]
        if comments[0]["id"] != root_id:
            comments.remove(root)
            comments.insert(0, root)
        last = comments[-1]
        resolved = last.get("unresolved") is False
        replies = comments[1:]
        if not resolved:
            outcome = "unresolved"
        elif any(reply.get("is_acknowledgement") for reply in replies):
            outcome = "accepted_acknowledged"
        elif replies and any(
            int(reply.get("patch_set") or 0) > int(root.get("patch_set") or 0)
            for reply in replies
        ):
            outcome = "resolved_after_update"
        elif replies:
            outcome = "resolved_after_discussion"
        else:
            outcome = "resolved_without_reply"
        threads.append(
            {
                "project": root.get("project"),
                "change_number": root.get("change_number"),
                "status": root.get("status"),
                "subject": root.get("subject"),
                "file": root.get("file"),
                "line": root.get("line"),
                "root_id": root_id,
                "root_message": root.get("message", ""),
                "root_author_key": root.get("author_key", ""),
                "root_patch_set": root.get("patch_set"),
                "root_updated": root.get("updated"),
                "comment_ids": [comment["id"] for comment in comments],
                "reply_count": len(comments) - 1,
                "resolved": resolved,
                "outcome": outcome,
                "is_substantive": root.get("is_substantive", False),
                "categories": root.get("categories", []),
                "last_patch_set": last.get("patch_set"),
                "last_updated": last.get("updated"),
            }
        )
    threads.sort(
        key=lambda thread: (
            str(thread.get("project")),
            int(thread.get("change_number") or 0),
            str(thread.get("root_id")),
        )
    )
    return threads


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True))
            stream.write("\n")
    temporary.replace(path)


def analyze_corpus(root: Path) -> dict[str, Any]:
    bundle_paths = sorted((root / "raw").glob("*/*.json"))
    records: list[dict[str, Any]] = []
    project_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    for path in bundle_paths:
        bundle = json.loads(path.read_text(encoding="utf-8"))
        change = bundle.get("change", {})
        project_counts[str(change.get("project") or "unknown")] += 1
        status_counts[str(change.get("status") or "unknown")] += 1
        records.extend(normalize_bundle(bundle))

    records.sort(
        key=lambda record: (
            str(record.get("project")),
            int(record.get("change_number") or 0),
            str(record.get("updated") or ""),
            str(record.get("id") or ""),
        )
    )
    threads = build_threads(records)
    substantive_roots = [
        record
        for record in records
        if record.get("kind") == "human_inline"
        and record.get("is_root")
        and record.get("is_substantive")
    ]
    category_counts: Counter[str] = Counter()
    for record in substantive_roots:
        category_counts.update(record.get("categories", []))

    summary: dict[str, Any] = {
        "schema_version": 1,
        "changes": len(bundle_paths),
        "records": len(records),
        "threads": len(threads),
        "human_inline_comments": sum(
            record.get("kind") == "human_inline" for record in records
        ),
        "robot_inline_comments": sum(
            record.get("kind") == "robot_inline" for record in records
        ),
        "change_messages": sum(
            record.get("kind") == "change_message" for record in records
        ),
        "human_root_comments": len(substantive_roots),
        "resolved_human_threads": sum(
            thread.get("resolved") and thread.get("is_substantive") for thread in threads
        ),
        "acknowledgements": sum(record.get("is_acknowledgement") for record in records),
        "automated_records": sum(record.get("is_automated") for record in records),
        "procedural_change_messages": sum(
            record.get("kind") == "change_message" and record.get("is_procedural")
            for record in records
        ),
        "substantive_change_messages": sum(
            record.get("kind") == "change_message" and record.get("is_substantive")
            for record in records
        ),
        "uncategorized_human_roots": sum(
            not record.get("categories") for record in substantive_roots
        ),
        "categories": dict(sorted(category_counts.items())),
        "projects": dict(sorted(project_counts.items())),
        "statuses": dict(sorted(status_counts.items())),
    }

    derived = root / "derived"
    write_jsonl(derived / "comments.jsonl", records)
    write_jsonl(derived / "threads.jsonl", threads)
    atomic_write_json(derived / "analysis.json", summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze a private Gerrit review corpus")
    parser.add_argument("--corpus", type=Path, default=Path("review-data"))
    args = parser.parse_args(argv)
    summary = analyze_corpus(args.corpus)
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

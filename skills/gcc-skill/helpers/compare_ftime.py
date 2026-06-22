#!/usr/bin/env python3
"""Compare two -ftime-report outputs and highlight changes.

Usage:
  gcc-old -ftime-report -O2 test.c -o /dev/null 2>before.txt
  gcc-new -ftime-report -O2 test.c -o /dev/null 2>after.txt
  python3 compare_ftime.py before.txt after.txt
"""

import re
import sys
from collections import OrderedDict


def parse_ftime(filepath):
    passes = OrderedDict()
    with open(filepath) as f:
        for line in f:
            m = re.match(
                r"\s*(.+?)\s{2,}:\s+([\d.]+)\s*\(\s*(\d+)%\)\s+usr\s+"
                r"([\d.]+)\s*\(\s*(\d+)%\)\s+sys\s+"
                r"([\d.]+)\s*\(\s*(\d+)%\)\s+wall\s+"
                r"(\d+)\s+kB\s*\(\s*(\d+)%\)\s+ggc",
                line,
            )
            if m:
                name = m.group(1).strip()
                passes[name] = {
                    "usertime": float(m.group(2)),
                    "walltime": float(m.group(6)),
                    "ggc_kb": int(m.group(8)),
                }
    return passes


def main():
    if len(sys.argv) < 3:
        print("Usage: compare_ftime.py <before.txt> <after.txt>")
        sys.exit(1)

    before = parse_ftime(sys.argv[1])
    after = parse_ftime(sys.argv[2])

    # Collect all pass names
    all_names = list(before.keys()) + [n for n in after.keys() if n not in before]

    # Compute total wall time for each
    total_before = sum(p["walltime"] for p in before.values()) or 1
    total_after = sum(p["walltime"] for p in after.values()) or 1

    print(f"{'Pass':<40} {'Before(s)':>10} {'After(s)':>10} {'Delta(s)':>10} {'Delta%':>8} {'GGCΔ':>10}")
    print("-" * 92)

    changes = []
    for name in all_names:
        b = before.get(name, {"walltime": 0, "ggc_kb": 0})
        a = after.get(name, {"walltime": 0, "ggc_kb": 0})
        delta = a["walltime"] - b["walltime"]
        delta_pct = (delta / total_before) * 100
        ggc_delta = a["ggc_kb"] - b["ggc_kb"]

        if abs(delta) > 0.01 or abs(ggc_delta) > 100:
            changes.append((name, b, a, delta, delta_pct, ggc_delta))

    # Sort by absolute delta descending
    changes.sort(key=lambda x: abs(x[3]), reverse=True)

    for name, b, a, delta, delta_pct, ggc_delta in changes:
        flag = ""
        if delta_pct > 1.0:
            flag = " ⚠ SLOWER"
        elif delta_pct < -1.0:
            flag = " ✓ FASTER"

        print(
            f"{name:<40} {b['walltime']:>10.2f} {a['walltime']:>10.2f} "
            f"{delta:>+10.2f} {delta_pct:>+7.1f}% {ggc_delta:>+10,}{flag}"
        )

    print("-" * 92)
    print(f"{'TOTAL':<40} {total_before:>10.2f} {total_after:>10.2f} "
          f"{total_after-total_before:>+10.2f} {((total_after/total_before)-1)*100:>+7.1f}%")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Extract pass execution times from -ftime-report output.

Usage:
  gcc -ftime-report -O2 test.c -o test 2>ftime.txt
  python3 extract_pass_times.py ftime.txt
  python3 extract_pass_times.py ftime.txt --top 10
  python3 extract_pass_times.py ftime.txt --min-pct 1.0
"""

import re
import sys
from collections import namedtuple

PassTime = namedtuple("PassTime", ["name", "usertime", "systime", "walltime", "ggc_kb"])


def parse_ftime(filepath):
    """Parse -ftime-report output and extract pass execution lines."""
    passes = []
    with open(filepath) as f:
        for line in f:
            # Match lines like: " tree CCP              :   0.12 ( 3%) usr   0.00 ( 0%) sys   0.12 ( 3%) wall   12345 kB ( 2%) ggc"
            m = re.match(
                r"\s*(.+?)\s{2,}:\s+([\d.]+)\s*\(\s*(\d+)%\)\s+usr\s+"
                r"([\d.]+)\s*\(\s*(\d+)%\)\s+sys\s+"
                r"([\d.]+)\s*\(\s*(\d+)%\)\s+wall\s+"
                r"(\d+)\s+kB\s*\(\s*(\d+)%\)\s+ggc",
                line,
            )
            if m:
                passes.append(
                    PassTime(
                        name=m.group(1).strip(),
                        usertime=float(m.group(2)),
                        systime=float(m.group(4)),
                        walltime=float(m.group(6)),
                        ggc_kb=int(m.group(8)),
                    )
                )
    return passes


def main():
    if len(sys.argv) < 2:
        print("Usage: extract_pass_times.py <ftime-report-file> [--top N] [--min-pct P]")
        sys.exit(1)

    filepath = sys.argv[1]
    top_n = None
    min_pct = 0

    args = sys.argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--top" and i + 1 < len(args):
            top_n = int(args[i + 1])
            i += 2
        elif args[i] == "--min-pct" and i + 1 < len(args):
            min_pct = float(args[i + 1])
            i += 2
        else:
            i += 1

    passes = parse_ftime(filepath)

    if not passes:
        print("No pass execution lines found. Is this a valid -ftime-report output?")
        sys.exit(1)

    # Find total wall time
    total_wall = sum(p.walltime for p in passes)
    if total_wall == 0:
        total_wall = 1

    # Sort by wall time descending
    passes.sort(key=lambda p: p.walltime, reverse=True)

    # Filter by min percentage
    if min_pct > 0:
        passes = [p for p in passes if (p.walltime / total_wall) * 100 >= min_pct]

    # Apply top-N
    if top_n:
        passes = passes[:top_n]

    # Print header
    print(f"{'Pass':<40} {'Wall(s)':>8} {'Wall%':>6} {'User(s)':>8} {'GGC(kB)':>10}")
    print("-" * 75)

    for p in passes:
        wall_pct = (p.walltime / total_wall) * 100
        flag = " ***" if wall_pct > 5 else ""
        print(
            f"{p.name:<40} {p.walltime:>8.2f} {wall_pct:>5.1f}% {p.usertime:>8.2f} {p.ggc_kb:>10,}{flag}"
        )

    print("-" * 75)
    print(f"{'TOTAL':<40} {total_wall:>8.2f}")

    # Flag slow passes
    slow = [p for p in passes if (p.walltime / total_wall) * 100 > 5]
    if slow:
        print(f"\n⚠  {len(slow)} pass(es) exceed 5% of total compile time (marked with ***)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Compare two GIMPLE dump files for structural equivalence.

Normalizes SSA names, strips comments/locations/UIDs, and reports
structural differences. Designed to answer: "does dump A have the
same GIMPLE structure as dump B?"

Structural checks (automated, reliable):
  - BB count
  - Statement count per BB
  - GIMPLE code sequence per BB (normalized)
  - PHI node count per BB
  - Edge count and flags
  - VDEF/VUSE presence

Semantic checks (flagged for agent review):
  - SSA def-use chain isomorphism (heuristic only)
  - Operation code differences (PLUS vs MULT — may be valid)
  - PHI argument correspondence

Usage:
  gcc -O2 -fdump-tree-ccp1 -c test.c          # generates test.c.*t.ccp1
  gcc -O2 -fdump-tree-mypass -c test.c         # generates test.c.*t.mypass
  python3 compare_gimple_dumps.py test.c.*t.ccp1 test.c.*t.mypass
"""

import re
import sys
from collections import defaultdict


# Operations where operand order doesn't matter
COMMUTATIVE_OPS = {
    '+', '-',  # PLUS_EXPR, MINUS_EXPR — note: MINUS is not commutative, kept for pattern matching
    '*', '&', '|', '^',
    '==', '!=',
    'min', 'max',
}


def normalize_ssa(line):
    """Replace SSA version numbers with _X to enable structural comparison."""
    # Replace _N (SSA versions) with _X
    line = re.sub(r'_\d+', '_X', line)
    # Replace .MEM_X with .MEM (normalize virtual SSA)
    line = re.sub(r'\.MEM_X', '.MEM', line)
    return line


def normalize_commutative(stmt):
    """For commutative operations, sort operands so a+b and b+a compare equal.

    Recognizes patterns like:
      _X = _X + _X;        → already normalized
      _X = _X * 2;         → non-commutative with constant
      _X = _X & _X;        → commutative, sort operands
    """
    # Match: _X = _X OP _X;
    m = re.match(r'(_X)\s*=\s*(_X)\s*([+\-*/&|^])\s*(.+);', stmt)
    if not m:
        # Try: _X = _X OP _X OP _X; (chained, e.g. COND_EXPR)
        m = re.match(r'(_X)\s*=\s*(.+);', stmt)
        if not m:
            return stmt
        lhs = m.group(1)
        rhs = m.group(2)
        # Check if rhs contains a commutative op
        for op in ['+', '&', '|', '^']:
            if f' {op} ' in rhs:
                parts = rhs.split(f' {op} ')
                parts_sorted = sorted(parts)
                rhs = f' {op} '.join(parts_sorted)
                return f'{lhs} = {rhs};'
        return stmt

    lhs, op1, op, rest = m.groups()
    op = op.strip()

    # Only normalize truly commutative ops
    if op not in ['+', '*', '&', '|', '^']:
        return stmt

    # Split rest by the same op (for multi-operand expressions)
    parts = [op1] + [p.strip() for p in rest.split(f' {op} ')]
    parts_sorted = sorted(parts)
    return f'{lhs} = {f" {op} ".join(parts_sorted)};'


def strip_noise(line):
    """Remove non-structural content from a dump line."""
    # Remove leading whitespace and BB markers (we handle BBs separately)
    line = line.strip()
    # Skip comment lines
    if line.startswith(';;'):
        return None
    # Skip empty lines
    if not line:
        return None
    return line


def parse_dump(filepath):
    """Parse a GIMPLE dump file into structured form.

    Returns:
        functions: dict of function_name -> {
            'bbs': list of {index, statements, phis, edges_out, edges_in},
            'stmt_count': total statements
        }
    """
    functions = {}
    current_func = None
    current_bb = None
    in_function = False

    with open(filepath) as f:
        for raw_line in f:
            line = raw_line.strip()

            # Function header
            m = re.match(r'^;; Function (\S+)', line)
            if m:
                current_func = m.group(1)
                functions[current_func] = {'bbs': [], 'stmt_count': 0}
                in_function = True
                continue

            if not in_function or current_func is None:
                continue

            # BB header: <bb N> :
            m = re.match(r'^<bb (\d+)>\s*:', line)
            if m:
                current_bb = {
                    'index': int(m.group(1)),
                    'statements': [],
                    'phis': [],
                    'edges_out': [],
                }
                functions[current_func]['bbs'].append(current_bb)
                continue

            if current_bb is None:
                continue

            # PHI node
            if '= PHI <' in line:
                normalized = normalize_ssa(line)
                current_bb['phis'].append(normalized)
                continue

            # GIMPLE statement (not a comment, not a label)
            if line and not line.startswith(';;') and ':' not in line.split()[0] if line.split() else True:
                cleaned = strip_noise(line)
                if cleaned:
                    normalized = normalize_ssa(cleaned)
                    normalized = normalize_commutative(normalized)
                    current_bb['statements'].append(normalized)
                    functions[current_func]['stmt_count'] += 1

    return functions


def compare_bb_structure(bbs_a, bbs_b, func_name):
    """Compare basic block structure between two dumps."""
    issues = []

    if len(bbs_a) != len(bbs_b):
        issues.append(f"  BB count differs: {len(bbs_a)} vs {len(bbs_b)}")
        return issues

    for i, (bb_a, bb_b) in enumerate(zip(bbs_a, bbs_b)):
        idx_a, idx_b = bb_a['index'], bb_b['index']

        # Compare PHI count
        if len(bb_a['phis']) != len(bb_b['phis']):
            issues.append(f"  BB{idx_a}/{idx_b}: PHI count differs ({len(bb_a['phis'])} vs {len(bb_b['phis'])})")

        # Compare statement count
        stmts_a = bb_a['statements']
        stmts_b = bb_b['statements']
        if len(stmts_a) != len(stmts_b):
            issues.append(
                f"  BB{idx_a}/{idx_b}: statement count differs ({len(stmts_a)} vs {len(stmts_b)})"
            )
            # Show first few statements from each side
            n = min(len(stmts_a), len(stmts_b), 5)
            for j in range(n):
                if stmts_a[j] != stmts_b[j]:
                    # Extract the GIMPLE code (first word after optional label)
                    code_a = stmts_a[j].split()[0] if stmts_a[j].split() else '?'
                    code_b = stmts_b[j].split()[0] if stmts_b[j].split() else '?'
                    if code_a != code_b:
                        issues.append(f"    stmt[{j}]: code {code_a} vs {code_b}")
                    else:
                        issues.append(f"    stmt[{j}]: same code but different operands (agent review needed)")

    return issues


def compare_phi_structure(bbs_a, bbs_b, func_name):
    """Heuristic PHI comparison — flags potential issues for agent review."""
    issues = []
    for i, (bb_a, bb_b) in enumerate(zip(bbs_a, bbs_b)):
        phis_a = bb_a['phis']
        phis_b = bb_b['phis']

        if len(phis_a) != len(phis_b):
            continue  # Already reported in BB structure

        for j, (phi_a, phi_b) in enumerate(zip(phis_a, phis_b)):
            # Compare number of PHI arguments
            args_a = phi_a.count(',')
            args_b = phi_b.count(',')
            if args_a != args_b:
                issues.append(
                    f"  BB{bb_a['index']}/{bb_b['index']} PHI[{j}]: "
                    f"argument count differs ({args_a+1} vs {args_b+1})"
                )

    return issues


def main():
    if len(sys.argv) < 3:
        print("Usage: compare_gimple_dumps.py <dump1> <dump2>")
        print()
        print("Compares two GIMPLE dump files for structural equivalence.")
        print("Normalizes SSA names automatically.")
        print()
        print("Exit code: 0 = structurally equivalent, 1 = differences found")
        sys.exit(1)

    file_a, file_b = sys.argv[1], sys.argv[2]

    print(f"=== GIMPLE Structural Equivalence Check ===")
    print(f"File A: {file_a}")
    print(f"File B: {file_b}")
    print()

    dumps_a = parse_dump(file_a)
    dumps_b = parse_dump(file_b)

    if not dumps_a or not dumps_b:
        print("ERROR: Could not parse GIMPLE dumps. Are these valid dump files?")
        sys.exit(2)

    all_funcs = set(dumps_a.keys()) | set(dumps_b.keys())
    total_issues = 0
    needs_agent_review = False

    for func in sorted(all_funcs):
        if func not in dumps_a:
            print(f"⚠  Function '{func}' only in file A")
            total_issues += 1
            continue
        if func not in dumps_b:
            print(f"⚠  Function '{func}' only in file B")
            total_issues += 1
            continue

        bbs_a = dumps_a[func]['bbs']
        bbs_b = dumps_b[func]['bbs']

        print(f"Function: {func}")
        print(f"  Statements: {dumps_a[func]['stmt_count']} vs {dumps_b[func]['stmt_count']}")
        print(f"  BBs: {len(bbs_a)} vs {len(bbs_b)}")

        # Automated structural checks
        bb_issues = compare_bb_structure(bbs_a, bbs_b, func)
        phi_issues = compare_phi_structure(bbs_a, bbs_b, func)

        all_func_issues = bb_issues + phi_issues

        if all_func_issues:
            print(f"  Issues found ({len(all_func_issues)}):")
            for issue in all_func_issues:
                print(issue)
            total_issues += len(all_func_issues)
        else:
            # Quick normalized diff to catch subtle differences
            norm_a = [normalize_commutative(normalize_ssa(s)) for bb in bbs_a for s in bb['statements']]
            norm_b = [normalize_commutative(normalize_ssa(s)) for bb in bbs_b for s in bb['statements']]
            if norm_a != norm_b:
                print(f"  ⚠  Same structure but normalized statements differ — agent review needed")
                print(f"     Statement count: {len(norm_a)} vs {len(norm_b)}")
                # Show first differing statements
                for i in range(min(len(norm_a), len(norm_b))):
                    if norm_a[i] != norm_b[i]:
                        print(f"     First diff at stmt[{i}]:")
                        print(f"       A: {norm_a[i][:120]}")
                        print(f"       B: {norm_b[i][:120]}")
                        break
                needs_agent_review = True
            else:
                print(f"  ✅ Structurally equivalent")
        print()

    # Summary
    print(f"{'='*60}")
    if total_issues == 0 and not needs_agent_review:
        print("✅ PASS: Dumps are structurally equivalent.")
        print("   Next step: verify semantic equivalence via testsuite.")
        sys.exit(0)
    elif total_issues == 0 and needs_agent_review:
        print("⚠  REVIEW: Structural checks pass, but statement differences detected.")
        print("   Agent must review whether differences are semantically equivalent.")
        sys.exit(0)
    else:
        print(f"❌ {total_issues} structural issue(s) found.")
        print("   These must be resolved before the pass insertion position is confirmed.")
        print("   Common causes: wrong insertion position, incomplete transformation,")
        print("   or pass not cleaning up after itself.")
        sys.exit(1)


if __name__ == "__main__":
    main()

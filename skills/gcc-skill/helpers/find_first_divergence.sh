#!/bin/bash
# Find the first GIMPLE pass where two compilations diverge.
# Useful for comparing correct (-O0) vs wrong (-O2) output,
# or before/after a compiler change.
#
# Usage:
#   mkdir dumps-correct dumps-wrong
#   cd dumps-correct && gcc -O2 -fdump-tree-all -c ../test.c
#   cd ../dumps-wrong && gcc -O0 -fdump-tree-all -c ../test.c
#   cd .. && bash find_first_divergence.sh dumps-correct dumps-wrong

set -euo pipefail

CORRECT_DIR="${1:-}"
WRONG_DIR="${2:-}"

if [ -z "$CORRECT_DIR" ] || [ -z "$WRONG_DIR" ]; then
    echo "Usage: $0 <correct-dumps-dir> <wrong-dumps-dir>"
    echo ""
    echo "Example:"
    echo "  mkdir dumps-correct dumps-wrong"
    echo "  cd dumps-correct && gcc -O2 -fdump-tree-all -c ../test.c"
    echo "  cd ../dumps-wrong && gcc -O0 -fdump-tree-all -c ../test.c"
    echo "  cd .. && bash $0 dumps-correct dumps-wrong"
    exit 1
fi

if [ ! -d "$CORRECT_DIR" ] || [ ! -d "$WRONG_DIR" ]; then
    echo "ERROR: Both directories must exist"
    exit 1
fi

echo "=== Finding first divergent pass ==="
echo "Correct: $CORRECT_DIR"
echo "Wrong:   $WRONG_DIR"
echo ""

# Get sorted list of tree dumps from correct dir
dumps=$(ls "$CORRECT_DIR"/*.t.* 2>/dev/null | sort -t. -k2 -n)

if [ -z "$dumps" ]; then
    echo "No tree dump files found (*.t.*)."
    echo "Did you compile with -fdump-tree-all?"
    exit 1
fi

found=0
for f in $dumps; do
    pass=$(basename "$f")
    wrong="$WRONG_DIR/$pass"

    if [ ! -f "$wrong" ]; then
        echo "  SKIP $pass (missing in wrong dir)"
        continue
    fi

    # Strip comment lines (;; ...) before comparing — they contain timestamps
    if ! diff -q <(grep -v '^;;' "$f" 2>/dev/null) <(grep -v '^;;' "$wrong" 2>/dev/null) >/dev/null 2>&1; then
        echo ""
        echo "=== DIVERGE at $pass ==="
        echo ""
        diff -u <(grep -v '^;;' "$f" 2>/dev/null) <(grep -v '^;;' "$wrong" 2>/dev/null) | head -80
        found=1
        break
    else
        echo "  OK   $pass"
    fi
done

if [ $found -eq 0 ]; then
    echo ""
    echo "No divergence found — all dumps match."
fi

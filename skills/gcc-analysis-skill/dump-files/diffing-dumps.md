# Comparing Dumps Between Versions

## Workflow: Find the Exact Pass Where IR Diverges

When comparing correct vs incorrect compilation (e.g., `-O0` vs `-O2`, or old GCC vs new GCC):

```bash
# 1. Dump all passes for both versions
mkdir dumps-correct dumps-wrong
cd dumps-correct && gcc -O0 -fdump-tree-all -c ../test.c
cd ../dumps-wrong && gcc -O2 -fdump-tree-all -c ../test.c

# 2. Sort dumps by pass number
ls -1 dumps-correct/*.t.* | sort -t. -k2 -n > correct-list.txt
ls -1 dumps-wrong/*.t.* | sort -t. -k2 -n > wrong-list.txt

# 3. Find first divergence
for f in $(cat correct-list.txt); do
  pass=$(basename "$f")
  wrong="dumps-wrong/$pass"
  if [ -f "$wrong" ]; then
    if ! diff -q "$f" "$wrong" > /dev/null; then
      echo "DIVERGE at $pass"
      diff -u "$f" "$wrong" | head -60
      break
    fi
  fi
done
```

## Automated Comparison Script

```bash
#!/bin/bash
# compare-dumps.sh — find the first pass where dumps diverge
CORRECT_DIR="$1"
WRONG_DIR="$2"

for f in "$CORRECT_DIR"/*.t.*; do
  pass=$(basename "$f")
  wrong="$WRONG_DIR/$pass"
  if [ -f "$wrong" ] && ! diff -q <(grep -v '^;;' "$f") <(grep -v '^;;' "$wrong") > /dev/null; then
    echo "=== DIVERGE at $pass ==="
    diff -u <(grep -v '^;;' "$f") <(grep -v '^;;' "$wrong")
    exit 0
  fi
done
echo "No divergence found"
```

## What to Look For

| Divergence Pattern | Likely Meaning |
|--------------------|---------------|
| Missing statement | Pass incorrectly deleted it |
| Extra statement | Pass created something it shouldn't |
| Changed constant | Pass folded incorrectly |
| Missing/extra PHI node | SSA update bug |
| Different CFG edge | Control flow was altered |
| VDEF/VUSE change | Memory ordering changed |

## Tips

- Strip `;;` comment lines before diffing — they contain timestamps that differ
- Normalize SSA name versions if comparing across different compilations (use `normalize-function-dump.sh` if available)
- Focus on the FIRST divergence — later divergences may be cascading effects

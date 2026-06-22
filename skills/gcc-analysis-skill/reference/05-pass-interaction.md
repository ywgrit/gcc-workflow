# Pass Interaction Testing

When a performance problem isn't caused by your pass directly but by how it interacts with other passes.

## Systematic Pass Interaction Matrix

```bash
# Test: does disabling pass X after your pass change the outcome?
for pass in ccp forwprop dom dce vrp fre pre; do
  echo "=== Testing without $pass ==="
  gcc -O2 -fdisable-tree-$pass -ftime-report test.c -o /dev/null 2>no-$pass.txt
done

# Compare each against baseline
for f in no-*.txt; do
  python3 helpers/compare_ftime.py baseline.txt "$f"
done
```

## Common Interactions

| Your Pass | Interacts With | Symptom |
|-----------|---------------|---------|
| Creates new constants | CCP, forwprop | Extra work for constant folders |
| Simplifies conditions | DOM, VRP, jump-threading | More threading opportunities → larger CFG |
| Removes dead code | DCE | DCE does less work (positive interaction) |
| Adds new PHI nodes | out-of-ssa, coalesce | More coalescing work |
| Changes loop structure | IVopts, vectorizer | Different optimization decisions |

## Finding the Interacting Pass

```bash
# Binary search: enable your pass, disable others one at a time
# to find which pass is most affected
gcc -O2 -fdisable-tree-ccp -ftime-report test.c -o /dev/null 2>no-ccp.txt
gcc -O2 -ftime-report test.c -o /dev/null 2>baseline.txt
python3 helpers/compare_ftime.py baseline.txt no-ccp.txt
```

## Dump File Analysis for Interaction

Compare the IR at key pipeline points with and without your pass:
```bash
# What does the IR look like just before RTL expand?
gcc -O2 -fdump-tree-optimized -c test.c
# Compare with your pass disabled
gcc -O2 -fdisable-tree-yourpass -fdump-tree-optimized -c test.c
```

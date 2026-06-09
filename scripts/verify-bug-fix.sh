#!/usr/bin/env bash
set -euo pipefail
# Verify a GCC bug fix.
# Usage: ./verify-bug-fix.sh --gcc /path/to/gcc --test minimal.c [--testsuite]

GCC="${GCC:-gcc}"
TEST_FILE=""
RUN_TESTSUITE=false

usage() {
    cat <<EOF
Usage: $0 [OPTIONS]

Options:
  --gcc PATH     Path to the GCC binary under test
  --test FILE    The minimal test case (required)
  --testsuite    Run full testsuite regression check
  -h, --help     Show this help
EOF
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --gcc)       GCC="$2"; shift ;;
        --test)      TEST_FILE="$2"; shift ;;
        --testsuite) RUN_TESTSUITE=true ;;
        -h|--help)   usage ;;
        *) echo "Unknown: $1"; usage ;;
    esac
    shift
done

if [[ -z "$TEST_FILE" ]]; then
    echo "ERROR: --test FILE is required"
    usage
fi

echo "=== Verifying Bug Fix ==="
echo "GCC: $GCC"
echo "Test: $TEST_FILE"
"$GCC" --version | head -1

pass_count=0
fail_count=0

# 1. The bug must be fixed
echo ""
echo "--- Bug Fix Check ---"

# Compile the minimal test case
if "$GCC" -O2 -c "$TEST_FILE" -o /tmp/verify_bug.o 2>&1 | tee /tmp/verify_bug_log.txt; then
    echo "  compile: OK"
    ((pass_count++))
else
    if grep -qi "internal compiler error\|segmentation fault\|ICE" /tmp/verify_bug_log.txt; then
        echo "  compile: STILL ICE — fix not working"
        ((fail_count++))
    else
        echo "  compile: FAIL (but not ICE — check test case)"
        ((fail_count++))
    fi
fi

# 2. Runtime check (for wrong-code bugs)
if [[ -f /tmp/verify_bug.o ]]; then
    if "$GCC" /tmp/verify_bug.o -o /tmp/verify_bug_exe 2>&1; then
        if /tmp/verify_bug_exe > /tmp/verify_bug_out.txt 2>&1; then
            echo "  runtime: OK"
            ((pass_count++))
        else
            echo "  runtime: FAIL (exit=$?) — possible wrong-code"
            ((fail_count++))
        fi
    fi
fi

# 3. No new ICEs on related files
echo ""
echo "--- Related File Check ---"

# Search for files that might use the same pattern
related=$(find "$(dirname "$TEST_FILE")" -name "*.c" -not -path "$TEST_FILE" 2>/dev/null | head -10 || true)
for f in $related; do
    if "$GCC" -O2 -c "$f" -o /dev/null 2>&1; then
        :
    else
        echo "  NEW ICE on: $f"
        ((fail_count++))
    fi
done

# 4. Testsuite (optional)
if $RUN_TESTSUITE; then
    echo ""
    echo "--- Testsuit Regression Check ---"
    make check-gcc RUNTESTFLAGS="dg.exp" 2>&1 | tail -20 || true
fi

# Summary
echo ""
echo "=== Verification Summary ==="
echo "Passed: $pass_count"
echo "Failed: $fail_count"

if [[ $fail_count -gt 0 ]]; then
    exit 1
fi

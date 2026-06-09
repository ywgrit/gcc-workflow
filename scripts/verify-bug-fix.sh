#!/usr/bin/env bash
# Verify a GCC bug fix.
# Usage: ./verify-bug-fix.sh --gcc /path/to/gcc --test minimal.c [--testsuite]
set -euo pipefail

GCC=""
TEST_FILE=""
RUN_TESTSUITE=false
EXPECT_OUTPUT=""

usage() {
    cat <<EOF
Usage: $0 --gcc PATH --test FILE [OPTIONS]

Required:
  --gcc PATH     Path to the GCC binary under test
  --test FILE    The minimal test case

Options:
  --expect-output STRING  Assert the compiled program's stdout contains STRING
  --testsuite    Run full testsuite regression check
  -h, --help     Show this help
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --gcc)             GCC="$2"; shift ;;
        --test)            TEST_FILE="$2"; shift ;;
        --expect-output)   EXPECT_OUTPUT="$2"; shift ;;
        --testsuite)       RUN_TESTSUITE=true ;;
        -h|--help)         usage; exit 0 ;;
        *) echo "Unknown option: $1"; usage; exit 1 ;;
    esac
    shift
done

if [[ -z "$GCC" ]]; then
    echo "ERROR: --gcc is required"
    usage
    exit 1
fi

if [[ -z "$TEST_FILE" ]]; then
    echo "ERROR: --test FILE is required"
    usage
    exit 1
fi

if [[ ! -x "$GCC" ]]; then
    echo "ERROR: GCC not found or not executable: $GCC"
    exit 1
fi

if [[ ! -f "$TEST_FILE" ]]; then
    echo "ERROR: test file not found: $TEST_FILE"
    exit 1
fi

echo "=== Verifying Bug Fix ==="
echo "GCC: $GCC"
echo "Test: $TEST_FILE"
"$GCC" --version 2>/dev/null | head -1 || true

pass_count=0
fail_count=0

# 1. The bug must be fixed
echo ""
echo "--- Bug Fix Check ---"

# Compile the minimal test case at -O2
if "$GCC" -O2 -c "$TEST_FILE" -o /tmp/verify_bug.o 2>/tmp/verify_bug_log.txt; then
    echo "  compile (-O2): OK"
    pass_count=$((pass_count + 1))
else
    if grep -qi "internal compiler error\|segmentation fault\|ICE" /tmp/verify_bug_log.txt; then
        echo "  compile (-O2): STILL ICE — fix not working"
        fail_count=$((fail_count + 1))
    else
        echo "  compile (-O2): FAIL (but not ICE — check test case)"
        fail_count=$((fail_count + 1))
    fi
fi

# Also compile at -O0
if "$GCC" -O0 -c "$TEST_FILE" -o /tmp/verify_bug_O0.o 2>/dev/null; then
    echo "  compile (-O0): OK"
    pass_count=$((pass_count + 1))
else
    echo "  compile (-O0): FAIL"
    fail_count=$((fail_count + 1))
fi

# 2. Runtime check (for wrong-code bugs)
if [[ -f /tmp/verify_bug.o ]]; then
    if "$GCC" -O2 /tmp/verify_bug.o -o /tmp/verify_bug_exe 2>/tmp/verify_bug_link_err; then
        actual_output=$(/tmp/verify_bug_exe 2>&1) || true
        runtime_exit=$?
        echo "  runtime (-O2): exit=$runtime_exit"
        pass_count=$((pass_count + 1))

        if [[ -n "$EXPECT_OUTPUT" ]]; then
            if echo "$actual_output" | grep -qF "$EXPECT_OUTPUT"; then
                echo "  output check: PASS (found '$EXPECT_OUTPUT')"
                pass_count=$((pass_count + 1))
            else
                echo "  output check: FAIL (expected '$EXPECT_OUTPUT', got '$actual_output')"
                fail_count=$((fail_count + 1))
            fi
        fi

        # Re-validate test oracle: compare -O2 vs -O0 output
        if [[ -f /tmp/verify_bug_O0.o ]]; then
            "$GCC" -O0 /tmp/verify_bug_O0.o -o /tmp/verify_bug_O0_exe 2>/dev/null || true
            if [[ -x /tmp/verify_bug_O0_exe ]]; then
                o0_output=$(/tmp/verify_bug_O0_exe 2>&1) || true
                if [[ "$actual_output" == "$o0_output" ]]; then
                    echo "  oracle (-O0 == -O2): PASS"
                    pass_count=$((pass_count + 1))
                else
                    echo "  oracle (-O0 == -O2): FAIL (outputs differ)"
                    echo "    -O0: $o0_output"
                    echo "    -O2: $actual_output"
                    fail_count=$((fail_count + 1))
                fi
            fi
        fi
    else
        echo "  link: FAIL"
        cat /tmp/verify_bug_link_err
        fail_count=$((fail_count + 1))
    fi
fi

# 3. Testsuite (optional)
if $RUN_TESTSUITE; then
    echo ""
    echo "--- Testsuite Regression Check ---"
    if make check-gcc RUNTESTFLAGS="dg.exp" 2>&1; then
        echo "  testsuite: PASS"
        pass_count=$((pass_count + 1))
    else
        echo "  testsuite: FAIL"
        fail_count=$((fail_count + 1))
    fi
fi

# Summary
echo ""
echo "=== Verification Summary ==="
echo "Passed: $pass_count"
echo "Failed: $fail_count"

if [[ $fail_count -gt 0 ]]; then
    exit 1
fi
exit 0

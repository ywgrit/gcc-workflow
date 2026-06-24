#!/usr/bin/env bash
# Verify a GCC bug fix.
# Usage: ./verify-bug-fix.sh --gcc /path/to/gcc --test minimal.c [--build-dir DIR] [--testsuite]
set -euo pipefail

GCC=""
BUILD_DIR=""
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
  --build-dir DIR        GCC build gcc/ directory for xgcc -B lookup
  --expect-output STRING  Assert the compiled program's stdout contains STRING
  --testsuite    Run full testsuite regression check
  -h, --help     Show this help
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --gcc)             GCC="$2"; shift ;;
        --build-dir)       BUILD_DIR="$2"; shift ;;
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

# Create a per-invocation temporary directory
WORKDIR=$(mktemp -d /tmp/gwa-verify-bug-XXXXXX)
trap "rm -rf $WORKDIR" EXIT

echo "=== Verifying Bug Fix ==="
echo "GCC: $GCC"
echo "Test: $TEST_FILE"
"$GCC" --version 2>/dev/null | head -1 || true

GCC_CMD=("$GCC")
if [[ -n "$BUILD_DIR" ]]; then
    if [[ ! -d "$BUILD_DIR" ]]; then
        echo "ERROR: build dir not found: $BUILD_DIR"
        exit 1
    fi
    GCC_CMD+=("-B$BUILD_DIR")
fi

pass_count=0
fail_count=0

# 1. The bug must be fixed
echo ""
echo "--- Bug Fix Check ---"

# Compile the minimal test case at -O2
if "${GCC_CMD[@]}" -O2 -c "$TEST_FILE" -o "$WORKDIR/bug_O2.o" 2>"$WORKDIR/O2_log"; then
    echo "  compile (-O2): OK"
    pass_count=$((pass_count + 1))
else
    if grep -qi "internal compiler error\|segmentation fault\|ICE" "$WORKDIR/O2_log"; then
        echo "  compile (-O2): STILL ICE — fix not working"
        fail_count=$((fail_count + 1))
    else
        echo "  compile (-O2): FAIL (but not ICE — check test case)"
        fail_count=$((fail_count + 1))
    fi
fi

# Also compile at -O0
if "${GCC_CMD[@]}" -O0 -c "$TEST_FILE" -o "$WORKDIR/bug_O0.o" 2>/dev/null; then
    echo "  compile (-O0): OK"
    pass_count=$((pass_count + 1))
else
    echo "  compile (-O0): FAIL"
    fail_count=$((fail_count + 1))
fi

# 2. Runtime check (for wrong-code bugs)
if [[ -f "$WORKDIR/bug_O2.o" ]]; then
    if "${GCC_CMD[@]}" -O2 "$WORKDIR/bug_O2.o" -o "$WORKDIR/bug_O2_exe" 2>"$WORKDIR/link_err"; then
        set +e
        actual_output=$("$WORKDIR/bug_O2_exe" 2>&1)
        runtime_exit=$?
        set -e
        echo "  runtime (-O2): exit=$runtime_exit"
        if [[ $runtime_exit -eq 0 ]]; then
            pass_count=$((pass_count + 1))
        else
            echo "  runtime (-O2): unexpected non-zero exit"
            fail_count=$((fail_count + 1))
        fi

        if [[ -n "$EXPECT_OUTPUT" ]]; then
            if echo "$actual_output" | grep -qF "$EXPECT_OUTPUT"; then
                echo "  output check: PASS (found '$EXPECT_OUTPUT')"
                pass_count=$((pass_count + 1))
            else
                echo "  output check: FAIL (expected '$EXPECT_OUTPUT', got '$actual_output')"
                fail_count=$((fail_count + 1))
            fi
        fi

        # Re-validate test oracle: compare -O2 vs -O0 output and exit status
        if [[ -f "$WORKDIR/bug_O0.o" ]]; then
            "${GCC_CMD[@]}" -O0 "$WORKDIR/bug_O0.o" -o "$WORKDIR/bug_O0_exe" 2>/dev/null || true
            if [[ -x "$WORKDIR/bug_O0_exe" ]]; then
                set +e
                o0_output=$("$WORKDIR/bug_O0_exe" 2>&1)
                o0_exit=$?
                set -e
                if [[ "$actual_output" == "$o0_output" && $runtime_exit -eq $o0_exit ]]; then
                    echo "  oracle (-O0 == -O2): PASS"
                    pass_count=$((pass_count + 1))
                else
                    echo "  oracle (-O0 == -O2): FAIL"
                    if [[ "$actual_output" != "$o0_output" ]]; then
                        echo "    -O0 stdout: $o0_output"
                        echo "    -O2 stdout: $actual_output"
                    fi
                    if [[ $runtime_exit -ne $o0_exit ]]; then
                        echo "    -O0 exit: $o0_exit"
                        echo "    -O2 exit: $runtime_exit"
                    fi
                    fail_count=$((fail_count + 1))
                fi
            fi
        fi
    else
        if [[ -n "$EXPECT_OUTPUT" ]]; then
            echo "  link: FAIL (--expect-output requires an executable test)"
            cat "$WORKDIR/link_err"
            fail_count=$((fail_count + 1))
        else
            echo "  runtime: SKIP (not executable — compile-only test)"
        fi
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

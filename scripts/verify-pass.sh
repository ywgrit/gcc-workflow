#!/usr/bin/env bash
set -euo pipefail
# Verify a GCC pass implementation.
# Usage: ./verify-pass.sh --gcc /path/to/gcc-install/bin/gcc [--testsuite] [--benchmark FILE]

GCC="${GCC:-gcc}"
GXX="${GXX:-g++}"
RUN_TESTSUITE=false
BENCHMARK_FILE=""
TEST_FILE=""

usage() {
    cat <<EOF
Usage: $0 [OPTIONS]

Options:
  --gcc PATH        Path to the GCC binary under test
  --gxx PATH        Path to the G++ binary (default: derived from --gcc)
  --test-file FILE  Compile and run a single test file
  --testsuite       Run 'make check-gcc' (requires build tree)
  --benchmark FILE  Compile and benchmark a test file
  -h, --help        Show this help
EOF
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --gcc)        GCC="$2"; shift ;;
        --gxx)        GXX="$2"; shift ;;
        --test-file)  TEST_FILE="$2"; shift ;;
        --testsuite)  RUN_TESTSUITE=true ;;
        --benchmark)  BENCHMARK_FILE="$2"; shift ;;
        -h|--help)    usage ;;
        *) echo "Unknown: $1"; usage ;;
    esac
    shift
done

echo "=== Verifying GCC Pass ==="
echo "GCC: $GCC"
"$GCC" --version | head -1

pass_count=0
fail_count=0

# 1. Compile test file
if [[ -n "$TEST_FILE" ]]; then
    echo ""
    echo "--- Compiling: $TEST_FILE ---"

    # With optimization (pass enabled)
    if "$GCC" -O2 -c "$TEST_FILE" -o /tmp/verify_pass_O2.o 2>&1; then
        echo "  -O2 compile: PASS"
        ((pass_count++))
    else
        echo "  -O2 compile: FAIL"
        ((fail_count++))
    fi

    # At -O0 (should always work)
    if "$GCC" -O0 -c "$TEST_FILE" -o /tmp/verify_pass_O0.o 2>&1; then
        echo "  -O0 compile: PASS"
        ((pass_count++))
    else
        echo "  -O0 compile: FAIL"
        ((fail_count++))
    fi

    # Link and run
    if "$GCC" -O2 /tmp/verify_pass_O2.o -o /tmp/verify_pass_O2 2>&1; then
        if /tmp/verify_pass_O2 > /tmp/verify_pass_out.txt 2>&1; then
            echo "  runtime (-O2): PASS"
            ((pass_count++))
        else
            echo "  runtime (-O2): FAIL (exit=$?)"
            ((fail_count++))
        fi
    fi
fi

# 2. Compile-time profiling
if [[ -n "$BENCHMARK_FILE" ]]; then
    echo ""
    echo "--- Compile-time profile: $BENCHMARK_FILE ---"
    "$GCC" -O2 -ftime-report -c "$BENCHMARK_FILE" -o /dev/null 2>&1 | \
        grep -E '(TOTAL|phase opt)' || true
fi

# 3. Testsuite
if $RUN_TESTSUITE; then
    echo ""
    echo "--- Running GCC testsuite ---"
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

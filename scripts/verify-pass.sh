#!/usr/bin/env bash
# Verify a GCC pass implementation.
# Usage: ./verify-pass.sh --gcc /path/to/gcc [--build-dir DIR] [--test-file FILE] [--expect-output STRING] [--dump-flag FLAG] [--dump-must-contain STRING] [--testsuite]
set -euo pipefail

GCC=""
BUILD_DIR=""
TEST_FILE=""
EXPECT_OUTPUT=""
DUMP_FLAG=""
DUMP_MUST_CONTAIN=""
RUN_TESTSUITE=false

usage() {
    cat <<EOF
Usage: $0 --gcc PATH [OPTIONS]

Required:
  --gcc PATH             Path to the GCC binary under test

Options:
  --build-dir DIR        GCC build gcc/ directory for xgcc -B lookup
  --test-file FILE       Compile and run a single test file
  --expect-output STRING Assert that the compiled program's stdout contains STRING
  --dump-flag FLAG       GCC dump flag (e.g. -fdump-tree-canon)
  --dump-must-contain STRING  Assert the dump file contains STRING
  --testsuite            Run 'make check-gcc' (requires build tree)
  -h, --help             Show this help
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --gcc)                GCC="$2"; shift ;;
        --build-dir)          BUILD_DIR="$2"; shift ;;
        --test-file)          TEST_FILE="$2"; shift ;;
        --expect-output)      EXPECT_OUTPUT="$2"; shift ;;
        --dump-flag)          DUMP_FLAG="$2"; shift ;;
        --dump-must-contain)  DUMP_MUST_CONTAIN="$2"; shift ;;
        --testsuite)          RUN_TESTSUITE=true ;;
        -h|--help)            usage; exit 0 ;;
        *) echo "Unknown option: $1"; usage; exit 1 ;;
    esac
    shift
done

if [[ -z "$GCC" ]]; then
    echo "ERROR: --gcc is required"
    usage
    exit 1
fi

if [[ ! -x "$GCC" ]]; then
    echo "ERROR: GCC not found or not executable: $GCC"
    exit 1
fi

# Create a per-invocation temporary directory
WORKDIR=$(mktemp -d /tmp/gwa-verify-pass-XXXXXX)
trap "rm -rf $WORKDIR" EXIT

echo "=== Verifying GCC Pass ==="
echo "GCC: $GCC"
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

# 1. Compile and run test file
if [[ -n "$TEST_FILE" ]]; then
    if [[ ! -f "$TEST_FILE" ]]; then
        echo "ERROR: test file not found: $TEST_FILE"
        exit 1
    fi

    echo ""
    echo "--- Compiling: $TEST_FILE ---"

    # With optimization (pass enabled)
    if "${GCC_CMD[@]}" -O2 -c "$TEST_FILE" -o "$WORKDIR/test_O2.o" 2>"$WORKDIR/O2_compile_err"; then
        echo "  -O2 compile: PASS"
        pass_count=$((pass_count + 1))
    else
        echo "  -O2 compile: FAIL"
        cat "$WORKDIR/O2_compile_err"
        fail_count=$((fail_count + 1))
    fi

    # At -O0 (should always work)
    if "${GCC_CMD[@]}" -O0 -c "$TEST_FILE" -o "$WORKDIR/test_O0.o" 2>"$WORKDIR/O0_compile_err"; then
        echo "  -O0 compile: PASS"
        pass_count=$((pass_count + 1))
    else
        echo "  -O0 compile: FAIL"
        cat "$WORKDIR/O0_compile_err"
        fail_count=$((fail_count + 1))
    fi

    # Link and run (only when the test file is executable; skip for compile-only tests)
    if [[ -f "$WORKDIR/test_O2.o" ]]; then
        if "${GCC_CMD[@]}" -O2 "$WORKDIR/test_O2.o" -o "$WORKDIR/test_O2_exe" 2>"$WORKDIR/link_err"; then
            set +e
            actual_output=$("$WORKDIR/test_O2_exe" 2>&1)
            runtime_exit=$?
            set -e
            if [[ $runtime_exit -eq 0 ]]; then
                echo "  runtime (-O2): exit=0"
                pass_count=$((pass_count + 1))
            else
                echo "  runtime (-O2): exit=$runtime_exit (expected 0)"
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
fi

# 2. Dump file check (compile in workdir so dump lands there)
if [[ -n "$DUMP_FLAG" && -n "$TEST_FILE" ]]; then
    echo ""
    echo "--- Dump check: $DUMP_FLAG ---"

    if [[ -z "$DUMP_MUST_CONTAIN" ]]; then
        echo "  ERROR: --dump-must-contain is required when --dump-flag is used"
        fail_count=$((fail_count + 1))
    else
        test_basename=$(basename "$TEST_FILE")
        dumpbase="$WORKDIR/$test_basename"
        if "${GCC_CMD[@]}" -O2 "$DUMP_FLAG" -dumpbase "$dumpbase" -c "$TEST_FILE" -o "$WORKDIR/dump_test.o" 2>"$WORKDIR/dump_err"; then
        # Dump files land under WORKDIR through -dumpbase.
        test_stem=$(basename "$TEST_FILE" .c)
        # GCC dump naming: <basename>.c.<NNN>t.<passname>
        dump_pattern="${test_stem}.c.*t.*"
        dump_files=$(find "$WORKDIR" -name "$dump_pattern" -type f 2>/dev/null || true)
        if [[ -n "$dump_files" ]]; then
            dump_file=$(echo "$dump_files" | head -1)
            if grep -qF "$DUMP_MUST_CONTAIN" "$dump_file" 2>/dev/null; then
                echo "  dump contains '$DUMP_MUST_CONTAIN': PASS"
                pass_count=$((pass_count + 1))
            else
                echo "  dump contains '$DUMP_MUST_CONTAIN': FAIL (not found in $dump_file)"
                fail_count=$((fail_count + 1))
            fi
        else
            echo "  dump file not found (flag: $DUMP_FLAG, pattern: $dump_pattern)"
            fail_count=$((fail_count + 1))
        fi
        else
        echo "  dump compilation failed"
        cat "$WORKDIR/dump_err"
        fail_count=$((fail_count + 1))
        fi
    fi
fi

# 3. Compile-time profiling (always run if test file provided)
if [[ -n "$TEST_FILE" ]]; then
    echo ""
    echo "--- Compile-time profile ---"
    "${GCC_CMD[@]}" -O2 -ftime-report -c "$TEST_FILE" -o /dev/null 2>&1 | grep -E '(TOTAL|phase opt)' || true
fi

# 4. Testsuite (optional)
if $RUN_TESTSUITE; then
    echo ""
    echo "--- Running GCC testsuite ---"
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

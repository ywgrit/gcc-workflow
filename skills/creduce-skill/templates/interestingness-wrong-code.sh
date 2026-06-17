#!/bin/bash
# Interestingness test for GCC wrong-code bug
# Returns 0 if wrong output is still produced (interesting), 1 if correct (not interesting)
#
# Usage: creduce ./interestingness-wrong-code.sh test.c

set -e
ulimit -t 30

GCC="${GCC:-gcc}"
GCC_BAD_FLAGS="${GCC_BAD_FLAGS:--O2}"
GCC_GOOD_FLAGS="${GCC_GOOD_FLAGS:--O0}"

# Compile with both flag sets
"$GCC" "$GCC_BAD_FLAGS" test.c -o test_bad
"$GCC" "$GCC_GOOD_FLAGS" test.c -o test_good

# Run both and compare output
BAD_OUTPUT=$(./test_bad)
GOOD_OUTPUT=$(./test_good)

if [ "$BAD_OUTPUT" != "$GOOD_OUTPUT" ]; then
    exit 0  # Output differs → bug still present → interesting
else
    exit 1  # Output matches → bug gone → not interesting
fi

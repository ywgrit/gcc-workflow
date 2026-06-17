#!/bin/bash
# Interestingness test for GCC ICE (Internal Compiler Error)
# Returns 0 if the bug is still present (interesting), 1 if fixed (not interesting)
#
# Usage: creduce ./interestingness-ice.sh test.c

set -e
ulimit -t 30

GCC="${GCC:-gcc}"
GCC_FLAGS="${GCC_FLAGS:--O2}"

# Compile: expect ICE (exit code != 0, message contains "internal compiler error")
if "$GCC" "$GCC_FLAGS" -c test.c -o /dev/null 2>&1 | grep -q "internal compiler error"; then
    exit 0  # Still ICE → interesting
else
    exit 1  # No ICE → not interesting, reduction went too far
fi

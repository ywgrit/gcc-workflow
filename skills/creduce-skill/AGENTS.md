# creduce-skill

Test case reduction for GCC bugs. Use C-Reduce first, CVise if stalled.

Templates: `templates/interestingness-ice.sh`, `templates/interestingness-wrong-code.sh`.
Strategies: `gcc-specific/reduction-strategies.md`.

Stop when ≤50 lines, single function, no system headers. Always verify reduction doesn't introduce UB (`-fsanitize=undefined`).

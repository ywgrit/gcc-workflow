# Round 1 Summary

The loop has not started implementation. Current work is research and evidence
collection:

- Query GCCWiki for `technique-match-pd`, `technique-gsi-iteration`, and
  `technique-ssa-update`.
- Read gcc-skill `reference/pass-insertion.md` to choose anchor passes.
- Run `helpers/find_first_divergence.sh` once a GCC build directory is known.
- Use `helpers/compare_gimple_dumps.py` to review candidate insertion points.
- Keep `scripts/verify-pass.sh` in the verification checklist for AC-4.

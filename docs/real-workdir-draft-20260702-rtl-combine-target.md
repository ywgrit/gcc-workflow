# RTL Combine Machine Description Pattern Workflow Draft

Date: 2026-07-02

Scope: understand and plan a target-side change that affects how the RTL combine
pass accepts machine description patterns such as `define_insn`. Do not edit
compiler source files in this phase.

Current worktree review base for later Humanize review: `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` (`Optimize (-1.0)**n to (real) (1 - ((n & 1) << 1)).`). This checkout is detached, so later implementation review must use this explicit base or a newer tested trunk commit, not a stale local `master`.

## Design

### Pattern Recognition Strategy

Combine does not invent target instructions by name. It builds a candidate RTL
pattern by substituting earlier insns into a later insn, then asks the generated
machine-description recognizer whether that RTL matches a `define_insn`.

Evidence:

- GCCWiki `pass-combine` (`wiki/passes/combine.md`) describes combine as an RTL pass that combines adjacent insns and matches the result against machine-description `define_insn` patterns.
- GCCWiki `component-target` (`wiki/components/target.md`) identifies `gcc/config/<arch>/<arch>.md` as the target machine-description source for `define_insn`, `define_expand`, and `define_split`.
- `gcc/doc/md.texi:108` documents `define_insn` as defining instruction patterns to which insns may be matched. The same section documents `match_operand`, `match_operator`, `match_dup`, conditions, constraints, and assembler templates.
- `gcc/doc/md.texi:135` says nameless patterns are not used for initial RTL generation but may permit simpler insns to be combined later. This is the key target-side mechanism for combine-only patterns. `*` names are dump/debug names with equivalent matching behavior.
- `gcc/genrecog.cc:5448` handles `DEFINE_INSN` by adding the pattern to the recognizer decision tree. `gcc/genrecog.cc:5457` also allows `recog_for_combine` to match a form with trailing clobbers removed.
- `gcc/combine.cc:3564` calls `recog_for_combine` to decide whether the combined pattern is a valid instruction.
- `gcc/combine.cc:11734` shows `recog_for_combine` first calling `recog_for_combine_1`; if that fails it may try limited canonical rewrites such as constant-pool placement or zero-extension transformations before recognizing again.

Working model for a future target change:

1. Identify the source sequence and the RTL shape before combine.
2. Dump the candidate pattern combine attempts using `-fdump-rtl-combine-details`.
3. Map the desired accepted RTL to an existing or new target `.md` pattern.
4. Prefer a target `.md` pattern when the operation is a real target instruction or a target-specific combine opportunity.
5. Prefer `define_split` or `define_insn_and_split` when combine creates a useful complex pattern that should be split into one or two recognized insns rather than emitted as a single instruction.
6. Do not add a middle-end or RTL pass unless dumps prove the opportunity cannot be expressed through existing combine recognition, split, or target hooks.

### Transformation Legality Checks

The target pattern must describe the exact semantics of the combined RTL and must not rely on accidental operand placement.

Legality checklist for a later implementation:

- Pattern RTL must preserve modes, signedness, condition-code behavior, memory side effects, and trapping behavior.
- Pattern predicates must reject operands that the target cannot support before reload.
- Pattern conditions must guard ISA features, tuning flags, and mode availability.
- Constraints must be compatible with LRA/reload, but combine recognition itself should not be treated as proof that every final constraint alternative is reload-safe.
- Avoid hard-register constraints in combine-only alternatives unless there is strong evidence; `gcc/combine.cc:11534` rejects combined insns that use hard-register constraints.
- If target-specific legality is too subtle for a pattern predicate or condition, audit `targetm.legitimate_combined_insn`; `gcc/combine.cc:11557` lets the target reject a recognized combined insn.
- For `define_split`, preparation statements must not create new pseudos in the restricted contexts described by `gcc/doc/md.texi:9350`.
- If using `define_insn_and_split`, ensure the split condition is intentional; `gcc/doc/md.texi:9502` documents that it combines `define_insn` and `define_split` behavior.

### IR and Data-Flow Invariants

Relevant combine invariants:

- Combine works on RTL after expansion and earlier RTL simplification. `gcc/passes.def:469` shows early RTL CSE and `gcc/passes.def:470` RTL fwprop before combine; `gcc/passes.def:501` runs `pass_combine`, followed by `pass_late_combine` and `pass_if_after_combine`.
- Candidate replacements are tried against `i2 -> i3`, `i1, i2 -> i3`, and sometimes four-insn combinations inside `try_combine`.
- Combine avoids duplicating volatile references, multiple EH side effects, and duplicated auto-increment side effects; these checks happen before target recognition in `try_combine`.
- `INSN_CODE` records the matched machine-description pattern. `gcc/doc/rtl.texi:4067` documents that it is the pattern code or `-1` if matching has not been attempted.
- `recog.cc` fills `recog_data` from the recognized insn. `gcc/recog.cc:2820` analyzes the insn and `gcc/recog.cc:2892` uses `recog_memoized`; `gcc/recog.cc:2902` records constraints and operand modes from `insn_data`.
- Full operand constraint checking is separate infrastructure. `gcc/recog.cc:3141` implements `constrain_operands`, including matching operands, register classes, memory/address constraints, and earlyclobber conflicts.

### Pass Ordering (with evidence from anchor-pass matching)

This task does not propose a new pass. The implementation surface is expected to be target machine descriptions under `gcc/config/<target>/`, using the existing `pass_combine` and generated recognizers.

Evidence:

- GCCWiki `component-passes` (`wiki/components/passes.md`) and `sources/gccint-pass-manager.md` describe pass registration in `gcc/passes.def`.
- `gcc/passes.def:460` enters RTL expansion and `gcc/passes.def:501` runs `pass_combine`.
- GCCWiki `pass-fwprop-rtl` (`wiki/passes/fwprop-rtl.md`) records that RTL fwprop prepares/usefully simplifies single-use register definitions before combine.
- `gcc-skill/reference/pass-insertion.md` says source-modified anchor-pass matching is required when adding a pass. Here the no-new-pass conclusion is the default unless target dumps prove combine cannot express the transformation.

Dump evidence strategy:

1. Compile a minimized source example with the current target compiler:
   ```sh
   $BUILD/gcc/xgcc -B$BUILD/gcc -O2 -S repro.c \
     -fdump-rtl-expand -fdump-rtl-fwprop-details \
     -fdump-rtl-combine-details -fdump-rtl-final
   ```
2. Inspect `*.combine` for `Trying ... -> ...`, `Successfully matched this instruction`, and `Failed to match this instruction`.
3. If current combine already recognizes the target pattern and final assembly is correct, stop with a no-code result.
4. If combine tries the right RTL but fails recognition, inspect or add a target `define_insn`/`define_insn_and_split`.
5. If combine produces too-complex RTL and then calls splitting, inspect the generated `split_insns` route. `gcc/combine.cc:3581` says machine-specific splitting is tried for unrecognized simple sets.
6. If the opportunity is absent before combine, inspect earlier RTL dumps (`expand`, `fwprop`, `cse2`) before considering a non-target change.

### GCC Context to Refresh During Humanize

Every Humanize RLCR implementation or review round must start by re-opening these references and name them in the round summary:

- GCCWiki `pass-combine` at `wiki/passes/combine.md`
- GCCWiki `component-target` at `wiki/components/target.md`
- GCCWiki `component-passes` at `wiki/components/passes.md`
- GCCWiki `technique-dump-output` at `wiki/techniques/dump-output.md`
- GCCWiki `component-testsuite` at `wiki/components/testsuite.md`
- GCCWiki `convention-test-naming` at `wiki/conventions/test-naming.md`
- GCCWiki `convention-changelog` at `wiki/conventions/changelog.md`
- GCCWiki source `gccint-rtl` at `sources/gccint-rtl.md`
- GCCWiki source `gccint-pass-manager` at `sources/gccint-pass-manager.md`
- gcc-skill `reference/pass-insertion.md`
- gcc-skill `reference/dump-analysis.md`
- Local source evidence: `gcc/combine.cc`, `gcc/recog.cc`, `gcc/genrecog.cc`, `gcc/doc/md.texi`, `gcc/passes.def`

### Humanize Handoff (review base and no-pass default)

Handoff rule: use review base `5b0da09f0ed5da80734c143d3ce2bacd78dc0c28` unless the user rebases and retests. The generated Humanize plan must make the review base visible.

No-pass/no-code default: if dump evidence shows current GCC already handles the intended target sequence, the workflow result is complete without a patch. A testsuite-only patch may be listed as non-blocking only if useful; it must not become a blocking acceptance criterion unless the user explicitly asks for it.

## Implementation Plan

### Files to create/modify

No compiler files are modified in this draft phase.

Potential later implementation files, once the target and motivating sequence are known:

- Modify: `gcc/config/<target>/<target>.md` or an included target `.md` file for the `define_insn`, `define_split`, or `define_insn_and_split`.
- Modify: `gcc/config/<target>/<target>.cc` only if `targetm.legitimate_combined_insn` or a target predicate/helper needs a C++ legality check.
- Create or modify: `gcc/testsuite/gcc.target/<target>/<name>.c` for a target-specific compile/assembly/RTL dump test.
- Modify: `gcc/testsuite/ChangeLog` or include a commit-message ChangeLog entry, following `convention-changelog`.

### Key GCC APIs

- `recog` / generated recognizer: tests candidate RTL against generated machine-description recognition.
- `recog_for_combine`: combine-specific wrapper around recognition, limited canonicalization, clobber handling, hard-register-constraint rejection, and `targetm.legitimate_combined_insn`.
- `split_insns`: generated splitter used when combine cannot recognize a complex candidate directly.
- `define_insn`: target pattern accepted by recognizer and used for final assembly emission.
- `define_split`: target-specific decomposition for unrecognized complex combine candidates.
- `define_insn_and_split`: compact form when an instruction pattern and split pattern are intentionally paired.
- `recog_data`, `insn_data`, `INSN_CODE`, `constrain_operands`: recognition and constraint metadata that explain why a target pattern matched or will later fail.

### Testing Strategy

Quick verification after any future target edit:

```sh
$BUILD/gcc/xgcc -B$BUILD/gcc -O2 -S repro.c \
  -fdump-rtl-combine-details
grep -E "Trying|Successfully matched|Failed to match" repro.c.*.combine
```

Target-specific tests:

- Prefer `gcc/testsuite/gcc.target/<target>/` for target-code changes.
- Use `dg-options "-O2 -fdump-rtl-combine-details"` when the combine decision itself is important.
- Use `scan-rtl-dump` or `scan-rtl-dump-not` when matching the RTL combine dump is stable enough; `gcc/testsuite/lib/scanrtl.exp` defines these helpers.
- Use `scan-assembler` or `scan-assembler-not` for final instruction selection when assembly spelling is the externally visible behavior.
- Add a runtime test only if the transformation has non-obvious semantic risk that assembly/RTL scans cannot cover.

Standard verification:

```sh
make -C $BUILD check-gcc RUNTESTFLAGS="gcc.target/<target>/<target>.exp=<test>.c"
```

Full verification for a target pattern affecting common RTL forms:

```sh
make -C $BUILD check-gcc RUNTESTFLAGS="gcc.target/<target>/<target>.exp"
make -C $BUILD check-gcc
```

## Non-Blocking Follow-Ups

- If current GCC already performs the combine, add a focused testsuite-only patch to preserve coverage.
- Add a short note to target maintainers explaining why the pattern is combine-only if the `.md` name is empty or starts with `*`.
- Consider documenting a local dump-reading recipe for the selected target once the exact target and reproducer are known.

## Open Questions

None block this draft. Before implementation, the exact target triple, target `.md` file, and source/RTL reproducer must be identified.

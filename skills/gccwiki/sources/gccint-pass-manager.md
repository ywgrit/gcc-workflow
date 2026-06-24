---
id: gccint-pass-manager
title: "GCC Pass Manager Reference (gccint Ch.9)"
type: source
source_category: gccint-manual
ir_levels: [gimple, rtl, ipa]
tags: [pass-gating, dump-output]
confidence: verified
gccint_sections: "9.1-9.7"
source_file: sources/gccint.md
retrieved_at: 2026-06-11
---

# GCC Pass Manager — Extracted from gccint Chapter 9

## 9.1 Parsing pass

The language front end is invoked once via `lang_hooks.parse_file`. The C front end
manually invokes the gimplifier on each function. The Fortran front end converts to
GENERIC first, which is later lowered to GIMPLE.

Key interfaces:
- `rest_of_decl_compilation` — for each top-level function/data declaration
- `rest_of_type_compilation` — for each complete type definition
- `cgraph_finalize_function` — for each function definition

## 9.2 Gimplification pass

Converts GENERIC (or front-end trees) into GIMPLE. Main entry: `gimplify_function_tree`
in `gimplify.cc`. Workhorse: `gimplify_expr`.

Callback return values:
- `GS_UNHANDLED` — not a language-specific construct
- `GS_ALL_DONE` — transformation complete, valid GIMPLE
- `GS_OK` — processed, re-examine
- `GS_ERROR` — error during transformation

## 9.3 Pass manager

Located in: `passes.cc`, `tree-optimize.c`, `tree-pass.h`
Pass order defined in: `passes.def`

Each pass defines a structure with:
- When it should run
- How it should run
- Required IR form / side data structures

Pass naming: passes with names starting with `*` do not dump anything.
Passes sharing a dump file use space-delimited prefix (e.g., `"ud dce"` → dump name `"dce"`).

## 9.4 IPA passes

### 9.4.1 Small IPA passes (`simple_ipa_opt_pass`)
Execute stage only, no summary hooks. All at once.

| Pass | Source File | Description |
|------|------------|-------------|
| `pass_ipa_free_lang_data` | `tree.cc` | Free front-end resources |
| `pass_ipa_function_and_variable_visibility` | `ipa-visibility.cc` | Symbol visibility |
| `pass_ipa_remove_symbols` | `passes.cc` | Reachability, remove unreachable |
| `pass_ipa_oacc` | `tree-ssa-loop.cc` | OpenACC processing group |
| `pass_ipa_pta` | `tree-ssa-structalias.cc` | Points-to analysis |
| `pass_target_clone` | `multiple_target.cc` | Multi-versioned functions |
| `pass_ipa_auto_profile` | `auto-profile.cc` | AutoFDO profile annotation |
| `pass_ipa_tree_profile` | `tree-profile.cc` | Branch probabilities, BB counts |
| `pass_ipa_free_fn_summary` | `ipa-fnsummary.cc` | Release inline summaries |
| `pass_ipa_increase_alignment` | `tree-vectorizer.cc` | Align arrays for vectorization |
| `pass_ipa_tm` | `trans-mem.cc` | Transactional memory |
| `pass_ipa_lower_emutls` | `tree-emutls.cc` | Lower TLS to libgcc emulation |

### 9.4.2 Regular IPA passes (`ipa_opt_pass_d`)
Execute in WHOPR mode. Have summary hooks in LGEN/WPA/LTRANS stages.

| Pass | Source File | Description |
|------|------------|-------------|
| `pass_ipa_whole_program_visibility` | `ipa-visibility.cc` | -fwhole-program opts |
| `pass_ipa_profile` | `ipa-profile.cc` | Inter-procedural profiling |
| `pass_ipa_icf` | `ipa-icf.cc` | Identical Code Folding |
| `pass_ipa_devirt` | `ipa-devirt.cc` | Devirtualization |
| `pass_ipa_cp` | `ipa-cp.cc` | IPA Constant Propagation |
| `pass_ipa_sra` | `ipa-sra.cc` | IPA SRA |
| `pass_ipa_fn_summary` | `ipa-fnsummary.cc` | Function summaries for inlining |
| `pass_ipa_inline` | `ipa-inline.cc` | Inlining |
| `pass_ipa_pure_const` | `ipa-pure-const.cc` | Pure/const discovery |
| `pass_ipa_modref` | `ipa-modref.cc` | Mod/ref analysis |
| `pass_ipa_reference` | `ipa-reference.cc` | Reference analysis |
| `pass_ipa_single_use` | `ipa-single-use.cc` | Single-use analysis |

### 9.4.3 Late IPA passes
Simple IPA passes after regular passes; in WHOPR mode see only partitioned units.

| Pass | Source File | Description |
|------|------------|-------------|
| `pass_materialize_all_clones` | `ipa.cc` | Produce all clones |
| `pass_omp_simd_clone` | `omp-simd-clone.cc` | OpenMP SIMD clones |

## 9.5 Tree SSA passes

Passes run after gimplification on GIMPLE SSA form:

| Pass | Source File | Description |
|------|------------|-------------|
| `pass_lower_omp` | `omp-low.cc` | Lower OpenMP constructs |
| `pass_expand_omp` | `omp-low.cc` | Expand parallel regions |
| `pass_lower_cf` | `gimple-low.cc` | Flatten COND_EXPR, move BIND_EXPR |
| `pass_lower_eh` | `tree-eh.cc` | Decompose TRY_FINALLY/TRY_CATCH |
| `pass_build_cfg` | `tree-cfg.cc` | Build CFG from GIMPLE |
| `pass_build_ssa` | `tree-into-ssa.cc` | Enter SSA form |
| `pass_early_warn_uninitialized` | `tree-ssa-uninit.cc` | Warn uninit (before opts) |
| `pass_late_warn_uninitialized` | `tree-ssa-uninit.cc` | Warn uninit (after opts) |
| `pass_dce` | `tree-ssa-dce.cc` | Dead code elimination (runs multiple times) |
| `pass_dominator` | `tree-ssa-dom.cc` | Dominator opts: copy/const prop, simplification, jump threading (runs multiple times) |
| `pass_forwprop` | `tree-ssa-forwprop.cc` | Forward propagate single-use variables |
| `pass_phiopt` | `tree-ssa-phiopt.cc` | PHI → conditional expressions |
| `pass_may_alias` | `tree-ssa-structalias.cc` | Flow-sensitive SSA points-to analysis |
| `pass_profile` | `tree-profile.cc` | Static branch probability estimation |
| `pass_lower_complex` | `tree-complex.cc` | Lower complex arithmetic |
| `pass_sra` | `tree-sra.cc` | Scalar Replacement of Aggregates |
| `pass_dse` | `tree-ssa-dse.cc` | Dead Store Elimination |
| `pass_tail_recursion` | `tree-tailcall.cc` | Tail recursion → iteration |
| `pass_tail_calls` | `tree-tailcall.cc` | Tail call optimization |
| `pass_ccp` | `tree-ssa-ccp.cc` | Conditional Constant Propagation |
| `pass_copy_prop` | `tree-ssa-copy.cc` | Copy propagation |
| `pass_vrp` | `tree-vrp.cc` | Value Range Propagation |
| `pass_merge_phi` | `tree-ssa-phiopt.cc` | Merge identical PHI nodes |
| `pass_reassoc` | `tree-ssa-reassoc.cc` | Reassociation |
| `pass_dse2` | `tree-ssa-dse.cc` | DSE after DCE |
| `pass_forwprop2` | `tree-ssa-forwprop.cc` | Forward propagation (2nd run) |
| `pass_phiopt2` | `tree-ssa-phiopt.cc` | PHI opts (2nd run) |
| `pass_cselim` | `tree-ssa-phiprop.cc` | Conditional store elimination |
| `pass_copy_prop2` | `tree-ssa-copy.cc` | Copy prop (2nd run) |
| `pass_dce2` | `tree-ssa-dce.cc` | DCE (2nd run) |
| `pass_ccp2` | `tree-ssa-ccp.cc` | CCP (2nd run) |
| `pass_pre` | `tree-ssa-pre.cc` | Partial Redundancy Elimination |
| `pass_sink_code` | `tree-ssa-sink.cc` | Code sinking |
| `pass_fre` | `tree-ssa-pre.cc` | Full Redundancy Elimination |
| `pass_isolate_erroneous_paths` | `tree-ssa-isolate-paths.cc` | Isolate erroneous paths |
| `pass_strlen` | `tree-ssa-strlen.cc` | String length optimization |
| `pass_thread_jumps` | `tree-ssa-threadedge.c` | Jump threading |
| `pass_vrp2` | `tree-vrp.cc` | VRP (2nd run) |
| `pass_dom2` | `tree-ssa-dom.cc` | DOM (2nd run) |
| `pass_ubsan` | `ubsan.cc` | Undefined behavior sanitizer |
| `pass_sanopt` | `sanopt.cc` | Sanitizer optimization |
| `pass_cleanup_eh` | `tree-eh.cc` | Cleanup EH |
| `pass_lower_resx` | `tree-eh.cc` | Lower RESX |
| `pass_lower_switch` | `tree-switch-conversion.cc` | Switch conversion |
| `pass_vect` | `tree-vect-loop.cc` + `tree-vect-slp.cc` | Vectorization |
| `pass_slp_vectorize` | `tree-vect-slp.cc` | SLP vectorization |
| `pass_complete_unroll` | `tree-ssa-loop-ivcanon.cc` | Complete unrolling |
| `pass_iv_optimize` | `tree-ssa-loop-ivopts.cc` | IV optimization |
| `pass_lim` | `tree-ssa-loop-im.cc` | Loop invariant motion |
| `pass_vectorize` | `tree-vectorizer.cc` | Loop vectorization |
| `pass_if_conversion` | `tree-if-conv.cc` | If-conversion for vectorization |
| `pass_loop_distribution` | `tree-loop-distribution.cc` | Loop distribution |
| `pass_loop_ivcanon` | `tree-ssa-loop-ivcanon.cc` | Loop canonicalization |
| `pass_laddress` | `tree-ssa-loop-ivopts.cc` | Loop address lowering |
| `pass_loop_prefetch` | `tree-ssa-loop-prefetch.cc` | Loop prefetch |
| `pass_unswitch` | `tree-ssa-loop-unswitch.cc` | Loop unswitching |
| `pass_recip` | `tree-ssa-math-opts.cc` | Reciprocal transforms |
| `pass_cse_reciprocals` | `tree-ssa-math-opts.cc` | CSE reciprocals |
| `pass_sincos` | `tree-ssa-math-opts.cc` | Sine/cosine optimization |
| `pass_optimize_bswap` | `tree-ssa-math-opts.cc` | Byte swap optimization |
| `pass_optimize_widening_mul` | `tree-ssa-math-opts.cc` | Widening multiplication |
| `pass_lower_vector` | `tree-vect-generic.cc` | Lower vector ops to scalar |
| `pass_warn_function_return` | `tree-cfg.cc` | Warn about return paths |
| `pass_warn_printf` | `tree-ssa-strlen.cc` | Warn printf format |
| `pass_fold_builtins` | `tree-ssa-ccp.cc` | Fold builtin calls |
| `pass_stdarg` | `tree-stdarg.cc` | stdarg optimization |
| `pass_cprop_hardreg` | `tree-ssa-dom.cc` | Hard register copy prop |
| `pass_uncprop` | `tree-ssa-dom.cc` | Undo copy prop for RTL |

## 9.6 RTL passes

| Pass | Source File | Description |
|------|------------|-------------|
| `pass_expand` | `cfgexpand.cc` | Expand GIMPLE to RTL |
| `pass_instantiate_virtual_regs` | `function.cc` | Instantiate virtual regs |
| `pass_into_cfg_layout_mode` | `cfgrtl.cc` | CFG layout mode |
| `pass_outof_cfg_layout_mode` | `cfgrtl.cc` | Exit CFG layout mode |
| `pass_jump` | `jump.cc` | Jump optimization |
| `pass_jump2` | `jump.cc` | Jump opt after CSE |
| `pass_rtl_dce` | `dce.cc` | RTL dead code elimination |
| `pass_cse` | `cse.cc` | Common Subexpression Elimination |
| `pass_fwprop` | `fwprop.cc` | RTL forward propagation |
| `pass_combine` | `combine.cc` | Instruction combination |
| `pass_if_after_combine` | `ifcvt.cc` | If-conversion after combine |
| `pass_partition_blocks` | `bb-reorder.cc` | Hot/cold partitioning |
| `pass_reginfo_init` | `reginfo.cc` | Register info init |
| `pass_outof_ssa` | `tree-outof-ssa.cc` | Out of SSA |
| `pass_loop2` | `loop-init.cc` | Loop optimization init |
| `pass_rtl_loop_done` | `loop-init.cc` | Loop optimization cleanup |
| `pass_rtl_move2reg` | `regmove.cc` | Register move optimization |
| `pass_rtl_unroll_and_peel_loops` | `loop-unroll.cc` | Unroll and peel |
| `pass_rtl_doloop` | `loop-doloop.cc` | Doloop optimization |
| `pass_rtl_loop_ivcanon` | `loop-ivcanon.cc` | RTL IV canonicalization |
| `pass_cse2` | `cse.cc` | CSE (2nd run) |
| `pass_gcse` | `gcse.cc` | Global CSE |
| `pass_rtl_pre` | `gcse.cc` | RTL PRE |
| `pass_ira` | `ira.cc` | Integrated Register Allocator |
| `pass_lra` | `lra.cc` | Local Register Allocator |
| `pass_reload` | `reload.cc` | Reload (legacy) |
| `pass_postreload_cse` | `postreload-gcse.cc` | Post-reload CSE |
| `pass_postreload_gcse` | `postreload-gcse.cc` | Post-reload GCSE |
| `pass_clean_state` | `final.cc` | Clean state |
| `pass_shorten_branches` | `final.cc` | Shorten branches |
| `pass_final` | `final.cc` | Final assembly output |
| `pass_peephole2` | `peephole2.cc` | Peephole optimization |
| `pass_split_all_insns` | `recog.cc` | Split all insns |
| `pass_split_before_regstack` | `recog.cc` | Split before regstack |
| `pass_stack_regs` | `reg-stack.cc` | Stack register conversion |
| `pass_convert_to_eh_region_ranges` | `except.cc` | EH region ranges |
| `pass_shorten_branches` | `final.cc` | Shorten branches |
| `pass_leaf_regs` | `final.cc` | Leaf register remapping |
| `pass_ree` | `ree.cc` | Redundant extension elimination |
| `pass_insert_vzeroupper` | `i386.cc` | x86 AVX vzeroupper |
| `pass_stv` | `i386.cc` | x86 Scalar-to-Vector |
| `pass_match_asm_constraints` | `function.cc` | Match asm constraints |
| `pass_sched` | `sched-rgn.cc` | Instruction scheduling |
| `pass_sched2` | `haifa-sched.cc` | Scheduling after reload |
| `pass_machine_reorg` | `target` | Machine-dependent reorg |
| `pass_cleanup_barriers` | `cfgrtl.cc` | Cleanup barriers |
| `pass_delay_slots` | `reorg.cc` | Delay slot filling |
| `pass_split_before_sched` | `recog.cc` | Split before scheduling |
| `pass_split_for_shorten_branches` | `recog.cc` | Split for shorten branches |
| `pass_variable_tracking` | `var-tracking.cc` | Variable tracking |
| `pass_rtl_seqabstr` | `seqabstr.cc` | Sequence abstraction |
| `pass_free_cfg` | `cfgrtl.cc` | Free CFG |
| `pass_df_initialize_no_opt` | `df-core.cc` | Dataflow init |
| `pass_df_initialize_opt` | `df-core.cc` | Dataflow init (opt) |
| `pass_df_finish` | `df-core.cc` | Dataflow cleanup |

## Pass Registration Pattern

To add a new GIMPLE pass:
1. Define a `pass_data` structure with pass name, gate, execute function, TODO flags, properties
2. Create a class inheriting from `gimple_opt_pass`
3. Implement `gate()` and `execute()` methods
4. Register in `passes.def` in the correct position relative to other passes

For RTL passes: inherit from `rtl_opt_pass` instead.
For IPA passes: inherit from `ipa_opt_pass_d` or `simple_ipa_opt_pass`.

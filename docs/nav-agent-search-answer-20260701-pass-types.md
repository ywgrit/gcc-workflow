GCC’s pass kinds are declared in local source as `enum opt_pass_type`:

- `GIMPLE_PASS`
- `RTL_PASS`
- `SIMPLE_IPA_PASS`
- `IPA_PASS`

Evidence: [tree-pass.h](/home/wx/Documents/github/compiler/gcc/gcc/tree-pass.h:30). The matching base classes are `gimple_opt_pass`, `rtl_opt_pass`, `ipa_opt_pass_d`, and `simple_ipa_opt_pass`: [tree-pass.h](/home/wx/Documents/github/compiler/gcc/gcc/tree-pass.h:115), [tree-pass.h](/home/wx/Documents/github/compiler/gcc/gcc/tree-pass.h:139), [tree-pass.h](/home/wx/Documents/github/compiler/gcc/gcc/tree-pass.h:195). The GCCWiki local page `component-passes` confirms the same four types and maps them to GIMPLE, RTL, and IPA: `/home/wx/.codex/skills/gccwiki/wiki/components/passes.md`.

For normal built-in GCC passes, the pass is registered into the pipeline by adding it to `gcc/passes.def` with `NEXT_PASS(...)` in the right pass list/order. The file defines lists such as `all_lowering_passes`, `all_small_ipa_passes`, `all_regular_ipa_passes`, `all_late_ipa_passes`, and `all_passes`: [passes.def](/home/wx/Documents/github/compiler/gcc/gcc/passes.def:30), [passes.def](/home/wx/Documents/github/compiler/gcc/gcc/passes.def:49), [passes.def](/home/wx/Documents/github/compiler/gcc/gcc/passes.def:163), [passes.def](/home/wx/Documents/github/compiler/gcc/gcc/passes.def:192), [passes.def](/home/wx/Documents/github/compiler/gcc/gcc/passes.def:199).

Mechanically, `passes.def` is processed into `pass-instances.def`; `pass_manager` includes that generated file to create pass member fields and build the pass tree: [pass_manager.h](/home/wx/Documents/github/compiler/gcc/gcc/pass_manager.h:112), [passes.cc](/home/wx/Documents/github/compiler/gcc/gcc/passes.cc:1577), [passes.cc](/home/wx/Documents/github/compiler/gcc/gcc/passes.cc:1602).

There is also a dynamic/plugin-style registration API: `register_pass_info` names a reference pass plus before/after/replace positioning, and `register_pass` hooks it into one of the five pass lists: [tree-pass.h](/home/wx/Documents/github/compiler/gcc/gcc/tree-pass.h:326), [passes.cc](/home/wx/Documents/github/compiler/gcc/gcc/passes.cc:1473), [passes.cc](/home/wx/Documents/github/compiler/gcc/gcc/passes.cc:1518).
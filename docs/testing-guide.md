# GCC Workflow Agents Testing Guide

Testing is split into layers because GCC development has very different costs at
each stage.

## Layer 0: Repository Infrastructure

Run these checks after changing this repository:

```bash
cd ~/gcc-workflow-agents
python3 -m unittest tests/test_workflow_quality.py
bash scripts/smoke-test.sh
```

These checks validate:

- GCCWiki frontmatter and cross-references.
- GCCWiki query and page-fetch helpers.
- Shell and Python helper syntax.
- Operational documentation consistency.
- The workflow task fixture, including draft and Humanize evidence flow.

## Layer 1: GCC Toolchain Availability

This layer requires a GCC trunk checkout and build directory.

```bash
cd ~/hgcc
mkdir -p build
cd build
../configure --enable-languages=c,c++ --enable-checking=yes --disable-multilib
make -j"$(nproc)"
./gcc/xgcc -B./gcc --version
```

Compile a single file with dumps:

```bash
cat > /tmp/test-pass.c <<'EOF'
int foo(int x, int y) {
    return x * 2 + y;
}
EOF

~/hgcc/build/gcc/xgcc -B~/hgcc/build/gcc \
  -O2 -fdump-tree-optimized \
  -c /tmp/test-pass.c -o /tmp/test-pass.o
```

## Layer 2: Workflow Smoke Test

Start Codex in a GCC worktree and describe a small design-only task:

```text
我要写一个 GIMPLE pass，把整数 x * 2 改写成 x + x。请处理这个任务。
```

Expected result:

- `docs/draft.md` exists in the GCC worktree.
- The draft cites relevant GCCWiki pages.
- The draft cites gcc-skill references or helpers for pass insertion and dump
  comparison.
- The draft discusses match.pd and existing pass coverage.
- No GCC source files are modified during this phase.

The prompt intentionally does not mention GCCWiki or gcc-skill. Those skills
must be triggered transparently by the workflow instructions.

For a repository-local quality gate, validate a completed task fixture:

```bash
python3 scripts/verify-workflow-task.py \
  --task tests/fixtures/workflow-task/gimple-mul2/task.md \
  --draft tests/fixtures/workflow-task/gimple-mul2/draft.good.md \
  --plan tests/fixtures/workflow-task/gimple-mul2/plan.good.md \
  --humanize-dir tests/fixtures/workflow-task/gimple-mul2/.humanize
```

This checks that:

- `docs/draft.md` has the required GCC pass-design sections.
- The draft cites multiple GCCWiki pages and gcc-skill references.
- The Humanize plan carries those GCCWiki and gcc-skill constraints forward.
- Humanize loop artifacts such as `goal-tracker.md` keep ACs and GCC helper
  usage visible.

## Layer 3: GCC Implementation Verification

This layer is for the Humanize implementation phase, after a human has reviewed
the draft or triage document.

Quick verification:

```bash
bash ~/gcc-workflow-agents/scripts/verify-pass.sh \
  --gcc ~/hgcc/build/gcc/xgcc \
  --build-dir ~/hgcc/build/gcc \
  --test-file /tmp/test-pass.c
```

Standard verification should run the relevant DejaGnu subset from the GCC build
tree. Full verification should include bootstrap, `make check-gcc`, and any
target-specific smoke checks required by the task.

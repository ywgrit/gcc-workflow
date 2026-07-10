# Gerrit Review Replay Evaluation

## Purpose

Historical replay measures whether the review workflow finds issues that were
later raised by human reviewers without leaking those comments into the agent
run. It evaluates review behavior; it does not turn historical comments into a
complete or infallible oracle.

## Dataset

Build the local label manifest after export and normalization:

```bash
python3 scripts/analyze_gerrit_reviews.py --corpus review-data
python3 scripts/build_review_replay.py --corpus review-data \
  --holdout-fraction 0.2
```

The current manifest contains 3,103 substantive root labels across 297 changes.
Its chronological, change-level split has 2,605 labels from 237 training changes
and 498 labels from 60 holdout changes. Keeping all threads from one change in
one split prevents patch-local leakage.

`review-data/derived/replay.jsonl` contains label metadata and pointers to the
private source bundles. It must not expose private comment text to the review
agent during a replay. Raw bundles and normalized labels are versioned in the
corpus, but reconstructed patches, model traces, and adjudication notes are not
part of the corpus snapshot and must be managed deliberately.

## Replay Protocol

1. Freeze the checklist, retrieval index, model, prompt, and tool versions.
2. Reconstruct the patch state immediately before each root comment. If that
   exact revision cannot be reconstructed, exclude the item and record why.
3. Give the agent the task description, base, pre-comment diff, current source
   needed for context, and allowed public GCCWiki evidence.
4. Hide the real thread, later patch sets, outcome, and Gerrit identities.
5. Run three modes on the same changes: checklist-only, retrieval-only, and
   hybrid checklist plus retrieval.
6. Normalize agent findings into file, location, failure mode, category, and
   severity. Deduplicate findings before matching.
7. Have an adjudicator match each finding to at most one historical root by
   semantics, not keyword overlap, and verify unsupported findings against the
   pre-comment tree.

## Metrics

- **Recall:** matched accepted historical roots divided by eligible accepted
  roots, reported overall and for reuse/redundancy, correctness/legality,
  ownership, tests, performance, and style.
- **Precision:** current-tree-supported agent findings divided by all
  actionable agent findings. A novel valid finding can be precise even when no
  historical reviewer mentioned it.
- **Unsupported findings per change:** claims not supported by the pre-comment
  source, tests, or authoritative documentation.
- **Actionable findings per change:** supported findings with a location,
  failure mode, and repair direction.
- **Review cost:** elapsed time, tool calls, and retrieved private threads.

Report bootstrap confidence intervals and paired per-change differences between
modes. Keep style-only results separate so high-volume nits cannot hide a loss
of behavioral recall.

## Leakage and Interpretation

The current playbook was derived from the complete corpus at the user's request.
Therefore, its 60-change holdout cannot support an unbiased retrospective score
without rebuilding the rules and retrieval index from training data only. Use
the manifest now for harness development, then obtain a defensible result by
either re-mining only the chronological training split or freezing this
playbook and evaluating future changes.

Historical review is selective: a missed human comment is not proof that the
agent was wrong, and a historical comment is not proof that the agent should
repeat it. Publish both recall and precision with adjudication notes, never a
single unqualified accuracy number.

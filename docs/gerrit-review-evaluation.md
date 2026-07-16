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

The current eligible manifest contains 2,621 resolved substantive human-thread
labels across 248 merged changes. Its 20% chronological replay uses a
change-level split with 198 training changes and 50 holdout changes. Keeping
every thread from one change in one split prevents patch-local leakage.

`review-data/derived/replay.jsonl` contains opaque semantic label references and
the digest/count of each task's chronological history snapshot. It contains no
private comment text and does not duplicate the full historical source IDs. It
must not expose private comment text to any review agent during replay.
The private runner recomputes those IDs from the source index and requires the
same digest before use. Raw bundles and normalized labels are versioned in the
corpus, but reconstructed patches, model traces, and adjudication notes are not
part of the corpus snapshot and must be managed deliberately.

## Replay Protocol

1. Freeze the checklist, retrieval index, model, prompt, and tool versions.
2. Reconstruct the patch state immediately before each root comment. If that
   exact revision cannot be reconstructed, exclude the item and record why.
3. Admit a historical change only when its latest source evidence is strictly
   earlier than the target's first root comment, and exclude the target change
   regardless of time.
4. Give the agent the task description, base, pre-comment diff, current source
   needed for context, and allowed public GCCWiki evidence.
5. Hide the real thread, later patch sets, outcome, and Gerrit identities.
6. Run the raw ordinary Codex baseline and the production two-stage treatment
   on the same sealed patch with the same model, effort, timeout, and fresh
   session settings. The treatment first captures ordinary candidates, then
   verifies them while applying the bounded hybrid context.
7. Require the treatment's private schema-v2 gate audit to bind both stage
   statuses, the exact ordinary final-message digest, the sealed context, and
   the final output. Do not accept a legacy single-stage audit.
8. Normalize agent findings into file, location, failure mode, category, and
   severity. Deduplicate findings before matching.
9. Reveal the original Gerrit roots only after both review outputs finish. Use
   two anonymous, order-swapped adjudicators to match each finding to at most
   one root by semantics, not keyword overlap, and verify unsupported findings
   against the pre-comment tree. Resolve disagreements with a third blind
   adjudication; never choose the more favorable score automatically.

Score already adjudicated JSONL runs with:

```bash
python3 scripts/score_review_replay.py \
  --tasks review-data/derived/replay.jsonl \
  --runs .humanize/gerrit-review-evaluation/replay-runs.jsonl \
  --output .humanize/gerrit-review-evaluation/replay-report.json
```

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

Any run using `full_corpus_diagnostic` knowledge is automatically marked
contaminated and cannot support an unbiased retrospective score. A defensible
historical run must rebuild both structured knowledge and raw retrieval from
the task's chronological, target-excluded source set. Use full-corpus mode only
to diagnose harness behavior.

Historical review is selective: a missed human comment is not proof that the
agent was wrong, and a historical comment is not proof that the agent should
repeat it. Publish both recall and precision with adjudication notes, never a
single unqualified accuracy number.

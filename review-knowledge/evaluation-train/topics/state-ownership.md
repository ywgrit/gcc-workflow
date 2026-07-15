# state_ownership

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-7BD99ED389ACBFB9` - Place mutable loop working state with its demonstrated owner

- Lifecycle: `active`; kind: `heuristic`; generality: `subsystem`; enforcement: `Conditional structural recommendation: request a nearer owner after the diff establishes the consumer boundary, and request bounded release only after establishing that the stored contents are optimization-temporary.`.
- Judgment: When consumer tracing shows that file-scope mutable working state belongs to one loop-transformation class or loop operation, prefer placing it with that owner. If its containers are needed only during one optimization, provide an end-of-optimization release point; otherwise retain an owner covering all demonstrated consumers.
- Reviewer intent: Keep mutable state confined to one loop transformation with that transformation, and bound temporary container storage to the optimization that uses it when that lifetime is demonstrated.
- Desired quality: Ownership colocated with demonstrated consumers and no longer-lived container storage than the optimization requires.
- Rationale: A nearer owner makes the relationship between working state and its transformation visible. When container contents are genuinely temporary, a bounded owner also avoids retaining that storage until compiler shutdown. File scope alone does not establish stale-state propagation, concurrency hazards, or cross-transformation interference.
- Scope: File-scope mutable containers or record objects used by loop-transformation code when their consumers may be confined to one transformation class or one loop optimization.
- Applies by paths: `gcc/*loop*.cc`, `hcc1/*loop*.cc`, `gcc/tree-loop-distribution.cc`, `hcc1/tree-loop-strip-mining.cc`
- Applies by languages: `c++`
- Applies by ir: `LOOP`
- Applies by keywords: `auto_vec`, `hash_set`, `loop_distribution`, `loop_info`, `static`, `tmp_array_vars`
- Applies by change_kinds: `implementation`
- Checks:
  - Locate mutable containers or record objects added or changed at file scope in loop-transformation code, and enumerate their reads and writes.
  - Determine whether every consumer belongs to one transformation class or one loop optimization; do not infer a lifetime boundary from a type or variable name alone.
  - For state claimed to be temporary, trace construction, container growth, last use, destruction, and explicit release to verify the proposed owner and boundary.
  - Inspect the changed declaration and all affected use sites to confirm that the actual diff implements the ownership change.
  - If file-scope placement remains, identify the concrete consumer or lifetime requirement that prevents a narrower owner.
- Counterexamples:
  - An immutable file-scope table is not mutable transformation working state.
  - Mutable state with demonstrated consumers beyond one transformation instance requires an owner that covers those consumers.
  - Moving state into a class whose instances themselves live until compiler shutdown improves locality but does not establish bounded storage.
- Taste dimensions: `ownership_clarity`, `encapsulation`
- Source intents: `hgcc-plugin:63087:c7574184_16ccf364`, `hgcc:62809:4ad156b6_bfa8c7d6`, `hgcc:62809:a69bc04c_06fd5997`
- Related cards: `HG-EXP-06B31A2AD33600A9`, `HG-EXP-18386B9D03934620`, `HG-EXP-22FDE816C105DA21`, `HG-EXP-4CC4A78F658EBD5E`, `HG-EXP-5378BF1A4BDBEB99`, `HG-EXP-833EF49BF223B6F6`, `HG-EXP-980C71BD57760FC1`, `HG-EXP-B95320DFFCFE87FA`, `HG-EXP-BA0E5CD5BD746385`, `HG-EXP-EC77FCC248EE56BC`

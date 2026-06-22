# GCC Pass Development — Design Standards

When brainstorming a new GCC pass, ensure the design covers these GCC-specific concerns. This supplements the general brainstorming process with domain-specific requirements.

## Design Must Cover

### 1. Pass Insertion Position
- Use anchor-pass GIMPLE matching methodology (`gcc-analysis-skill`)
- Never hardcode. Verify with dump comparison.
- Document the candidate positions considered and why each was accepted/rejected.

### 2. Existing Coverage Check
- Is the transformation already handled by `match.pd`?
- Does any existing pass already do this? (Search GCC source and GCCWiki)
- If partially covered, what does the new pass add?

### 3. Transformation Legality
- For every pattern: what types are safe? What conditions must hold?
- Side effects, volatile, atomic, EH — handled correctly?
- Signed integer overflow — defined or undefined behavior in your transformation?

### 4. SSA Update Strategy
- `update_stmt()` vs `TODO_update_ssa` — which and why?
- Memory SSA (VDEF/VUSE) — preserved correctly?

### 5. Verification Plan
- Positive tests: the pattern SHOULD fire
- Negative tests: the pattern should NOT fire (wrong constant, wrong type, side effects)
- Anchor-pass GIMPLE equivalence verification
- Final: bootstrap + testsuite + aarch64 smoke

## Design Doc Location

Save the design to `docs/draft.md` in the active GCC workspace. This serves as input to humanize gen-plan.

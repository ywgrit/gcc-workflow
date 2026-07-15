# commit_message_structure

Generated from the canonical experience JSON. Do not edit by hand.

## `HG-EXP-8B437084118DD222` - Structure a multi-kind warning-cleanup message

- Lifecycle: `active`; kind: `case_lesson`; generality: `case_specific`; enforcement: `A direct metadata rewrite request for this patch shape; no domain-wide mandatory template or discoverability claim is supported.`.
- Judgment: For a component-scoped cleanup covering several warning kinds, a reviewer may request a component-bearing subject and a body that separates those kinds. This does not establish mandatory numbering, literal tag syntax, or a domain-wide template.
- Reviewer intent: Present a component-specific warning cleanup with explicit component context and visibly separate treatment of the warning kinds already named.
- Desired quality: A concise commit message whose organization makes its already-stated cleanup items easy to distinguish.
- Rationale: The original body already identified the warning kinds. The requested replacement reorganized that information and added component context; it did not establish a routing or search benefit or show that the categories otherwise required reconstruction from the diff. The cited patch-format record supports only a component-style subject and explanatory body.
- Scope: Commit-message rewrites for component-specific cleanups whose existing body names multiple warning kinds but presents them in compact prose.
- Applies by paths: `/COMMIT_MSG`
- Applies by languages: `commit-message`
- Applies by ir: `NONE`
- Applies by keywords: `warning`, `warnings`
- Applies by change_kinds: `commit_message`
- Checks:
  - Read the proposed subject and body and identify whether the message itself describes one warning kind or several.
  - When several kinds are present, check whether the body keeps the already-stated kinds distinct through separate sentences, lines, or a list.
  - Check whether the subject supplies the intended component context without requiring a particular tag syntax.
  - Confirm that the rewrite reorganizes supported information rather than introducing additional scope or motives.
- Counterexamples:
  - A cleanup covering one warning kind does not need a list merely to imitate the observed structure.
  - A message that already supplies component context and clearly separates its cleanup items need not adopt a particular tag or numbering syntax.
  - A cleanup with no single component should not be assigned an invented component tag.
- Taste dimensions: `commit_message_clarity`, `information_structure`, `review_proportionality`
- Source intents: `hgcc:61874:a2f35de0_1f6d5573`
- Related cards: `HG-EXP-126F62F570236D74`, `HG-EXP-2D6BE2670F8F212F`, `HG-EXP-3ACA3919C7D32AB8`, `HG-EXP-D6F37742BF87BDD1`, `HG-EXP-DDE3B21E4E45E82A`

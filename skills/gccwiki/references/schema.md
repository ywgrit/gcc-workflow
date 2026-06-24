# GCCWiki Schema Reference

Condensed frontmatter schema for all page types.

## Required Fields by Page Type

### wiki-pass
- `id` (pass-*): unique page identifier
- `title`: human-readable title
- `type`: always "pass"
- `ir_level`: gimple | rtl | ipa
- `pass_category`: tree-ssa | rtl-opt | ipa-opt | analysis
- `source_file`: path in GCC source tree
- `tags`: from data/tags.yaml
- `confidence`: verified | source-reported | inferred
- `sources`: list of source IDs
- `related`: list of related page IDs

### wiki-technique
- `id` (technique-*): unique page identifier
- `title`: human-readable title
- `type`: always "technique"
- `ir_level`: gimple | rtl | ipa
- `tags`: from data/tags.yaml
- `confidence`: verified | source-reported | inferred
- `sources`: list of source IDs
- `related`: list of related page IDs

### wiki-pattern
- `id` (pattern-*): unique page identifier
- `title`: human-readable title
- `type`: always "pattern"
- `tags`: from data/tags.yaml
- `symptoms`: list of observable symptoms
- `candidate_fixes`: list of technique/page IDs
- `confidence`: verified | source-reported | inferred
- `sources`: list of source IDs
- `related`: list of related page IDs

### wiki-convention
- `id` (convention-*): unique page identifier
- `title`: human-readable title
- `type`: always "convention"
- `convention_type`: coding-style | changelog | test-naming | patch-format | review-checklist
- `tags`: from data/tags.yaml
- `confidence`: verified | source-reported | inferred
- `sources`: list of source IDs
- `related`: list of related page IDs

### wiki-component
- `id` (component-*): unique page identifier
- `title`: human-readable title
- `type`: always "component"
- `tags`: from data/tags.yaml
- `confidence`: verified | source-reported | inferred
- `sources`: list of source IDs
- `related`: list of related page IDs

## Confidence Levels

- `verified`: GCC internals manual + source code evidence
- `source-reported`: GCC wiki, mailing list, or blog post
- `inferred`: synthesized from multiple sources

## Source IDs

- `gccint-*`: from the GCC internals manual (gcc/doc/gccint.texi)
- `source-*`: from GCC source code
- `wiki-*`: from GCC wiki (gcc.gnu.org/wiki)
- `list-*`: from gcc-patches or gcc mailing list
- `blog-*`: from community blog posts or talks

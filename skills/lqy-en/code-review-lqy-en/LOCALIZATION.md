# code-review-lqy-en localization

- Upstream skill: `code-review`
- Upstream path: `upstream/mattpocock/skills/engineering/code-review`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/code-review-zh`
- LQY installable path (Chinese): `skills/matt-lqy-core/code-review-lqy`
- LQY English installable path: `skills/lqy-en/code-review-lqy-en`
- Translated from: `skills/matt-lqy-core/code-review-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained. Keep this file updated when upstream or zh baseline changes.
- Migration: replaces deleted `skills/matt-lqy-in-progress/review-lqy`; no compatibility alias is kept.
- LQY simplification: keeps the fixed-point and parallel Standards/Spec contract, forbids a third design-smell axis, and blocks only on evidence-backed Critical/High findings.
- LQY clean gate: after Broad Review accepts the implementation direction and any minimal blocking fixes pass focused verification, freezes the current fixed-point changed-files scope and runs `$clean-lqy-en` once; oversized work stops before cleanup.
- LQY review budget: one broad dual-axis review plus at most one focused closure using the same agents; cleanup changes trigger closure, which checks only original findings and post-broad Critical/High regressions. The four-review-call maximum is a local control, not an upstream requirement. Upstream sets no per-reviewer round limit and neither does LQY (the earlier 6/3 round caps were removed as too short). Which reviewer type is used comes from the project's `docs/agents/agent-runtime.md`; the skill body stays harness-neutral.
- Spec authority: parent Spec commitments remain authoritative when the implementation agent revises its Ticket. Findings requiring a Spec change return to human decision and pause only the affected Ticket/dependents; editing the Ticket cannot waive the Spec.
- Report length: upstream says "Under 400 words" per axis and sets no round limit. LQY reports default to a target of 1,000 Chinese characters (about 600 words in this English edition), not a hard truncation limit; retain finding locations, contracts, evidence and impact even when a longer report is needed.
- LQY Spec finding rule: Spec findings target missing or wrong user-visible behavior; a missing defensive check/state/validation is not Critical/High unless a real (not hypothetical) data-corruption or duplicate-external-action path is shown.

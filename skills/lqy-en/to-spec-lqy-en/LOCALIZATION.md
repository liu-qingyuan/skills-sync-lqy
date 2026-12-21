# to-spec-lqy-en localization

- Upstream skill: `to-spec`
- Upstream path: `upstream/mattpocock/skills/engineering/to-spec`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/to-spec-zh`
- LQY installable path (Chinese): `skills/matt-lqy-core/to-spec-lqy`
- LQY English installable path: `skills/lqy-en/to-spec-lqy-en`
- Translated from: `skills/matt-lqy-core/to-spec-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained. Keep this file updated when upstream or zh baseline changes.
- LQY extension: GitHub Ralph-ready parent specs provision the exact branch worktree/upstream and allowlisted local `.codex/config.toml` before issue creation, then publish without a label, validate the readback, and apply `ready-for-agent` last. Other tracker and non-Ralph flows retain upstream behavior.
- LQY extension: before presenting or publishing, review the complete draft with `codebase-design-lqy-en`, GitNexus evidence, and `simple-lqy-en`, then apply the findings.
- LQY adaptation: minimally sufficient scope replaces exhaustive story lists. Record critical business assumptions, input representativeness, validation/deployment configuration differences, and evidence limits within existing sections; technical success alone is not business acceptance or production readiness.
- Confirmed-scope policy: first run the confirmed core path. Drafting and review cannot promote unconfirmed security/access-control or completeness suggestions into requirements or acceptance criteria. Surface essential missing prerequisites before drafting; return late discoveries to discussion instead of silently filling or hiding the gap.
- LQY verification note: validation status is not copied into acceptance criteria or modeled as product state; parts not yet run for real get one line at the end of Further Notes.

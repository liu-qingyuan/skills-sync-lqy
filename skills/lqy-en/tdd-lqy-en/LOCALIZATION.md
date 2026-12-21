# tdd-lqy-en localization

- Upstream skill: `tdd`
- Upstream path: `upstream/mattpocock/skills/engineering/tdd`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/tdd-zh`
- LQY English installable path: `skills/lqy-en/tdd-lqy-en`
- Translated from: `skills/matt-lqy-core/tdd-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained; this English edition is translated from the Chinese LQY installable. Keep this file updated when upstream or zh baseline changes.
- LQY design: each RED/GREEN cycle extends a smallest coherent current Interface instead of creating feature-specific production shape.
- Testing architecture: `TEST-STRATEGY.md` owns the former TEA layer/mock/contract decisions; mechanical refactoring-smell rules are removed.
- LQY anti-defensive coding: no guards, fallbacks, broad catches, silent defaults, token/version checks or "unverified/unknown" states for scenarios that cannot happen; validate only at system boundaries (adapted from Anthropic prompting best practices and OpenAI Codex guidance).

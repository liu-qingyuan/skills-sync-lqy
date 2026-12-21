# diagnosing-bugs-lqy-en localization

- Upstream skill: `diagnosing-bugs`
- Upstream path: `upstream/mattpocock/skills/engineering/diagnosing-bugs`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/diagnosing-bugs-zh`
- LQY English installable path: `skills/lqy-en/diagnosing-bugs-lqy-en`
- Translated from: `skills/matt-lqy-core/diagnosing-bugs-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained. Keep this file updated when upstream or zh baseline changes.
- Performance: `PERFORMANCE.md` adapts Yourdon & Constantine, *Structured Design*, Ch. 15 (measure first, prioritize by measured share and gain vs. cost, remove work before changing implementation or structure, one change at a time, revert when not worth it). The priority formula is reduced to a gain/cost comparison; macros/inlining, parameter passing, flattening/compression details and historical percentages are omitted. Loaded only after a performance problem is located.

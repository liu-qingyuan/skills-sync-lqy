# setup-matt-pocock-skills-lqy-en localization

- Upstream skill: `setup-matt-pocock-skills`
- Upstream path: `upstream/mattpocock/skills/engineering/setup-matt-pocock-skills`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/setup-matt-pocock-skills-zh`
- Translated from: `skills/matt-lqy-core/setup-matt-pocock-skills-lqy` (Chinese LQY installable)
- LQY English installable path: `skills/lqy-en/setup-matt-pocock-skills-lqy-en`
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, translated into English from the Chinese LQY installable and self-contained. Keep this file updated when upstream, the zh baseline or the Chinese LQY installable changes.
- LQY policy: fixed defaults — GitHub Issues, canonical triage labels, single-context domain docs, English output, root `AGENTS.md`, and local Feature records. Use upstream setup for tracker/layout customization.
- Agent runtime adapter: the only question setup asks is Codex / Pi / Claude Code, defaulting to the agent running the session (or the runtime already recorded). Setup writes `docs/agents/agent-runtime.md` from `agent-runtime-*.md`, binding the Ralph worker, reviewer type and `<skills-root>`; review always follows the same runtime. Claude Code also gets a local `CLAUDE.md` importing `@AGENTS.md` and `.claude/agents/lqy-reviewer.md` (read-only, no `Agent` or GitNexus). Switching runtime means rewriting that one file, not editing skills.
- Feature tooling is self-contained; paths/fingerprint bind facts, not review results. The gate defaults on in setup and authorized implementation delivery, including existing uninitialized projects, without a separate activation marker. Empty projects or failing business tests defer installation without inventing records; the delivery owner enables the first tested capability before review. Explicit opt-outs and hook conflicts are respected; read-only work and skill synchronization do not install hooks. Independent workers may review separate pages; one integrator owns installation and shared Git/build writes. Legacy records, scope, and custom hooks are preserved; gates are not locks or business tests.
- English edition: feature-record pages use the required headings `## Current behavior` and `## Limitations and remaining work`.

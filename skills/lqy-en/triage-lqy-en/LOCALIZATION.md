# triage-lqy-en localization

- Upstream skill: `triage`
- Upstream path: `upstream/mattpocock/skills/engineering/triage`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/triage-zh`
- LQY installable path (Chinese): `skills/matt-lqy-core/triage-lqy`
- LQY English installable path: `skills/lqy-en/triage-lqy-en`
- Translated from: `skills/matt-lqy-core/triage-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained. Keep this file updated when upstream or zh baseline changes.
- LQY extension: ordinary GitHub issues entering the Ralph backlog use `publish_ready_issue.py` plus the repository-bound `ralph-plan-lqy-en` producer adapter for shared Git contract resolution, typed workspace provision, body/brief readback, status cleanup, and label-last publication. PRs retain native head/base handling and never enter this flow; Ralph publication does not use assignees.

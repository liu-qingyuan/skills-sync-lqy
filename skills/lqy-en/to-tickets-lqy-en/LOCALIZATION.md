# to-tickets-lqy-en localization

- Upstream skill: `to-tickets`
- Upstream path: `upstream/mattpocock/skills/engineering/to-tickets`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/to-tickets-zh`
- LQY installable path (Chinese): `skills/matt-lqy-core/to-tickets-lqy`
- LQY English installable path: `skills/lqy-en/to-tickets-lqy-en`
- Translated from: `skills/matt-lqy-core/to-tickets-lqy` (Chinese LQY installable)
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, copied from the Chinese baseline and self-contained. Keep this file updated when upstream or zh baseline changes.
- LQY extension: GitHub Ralph-ready Ticket sets require a Git-bound parent spec and use `publish_ticket_set.py` plus the repository-bound `ralph-plan-lqy-en` producer adapter for frozen parent/child contract validation, same-branch external blocker compatibility, typed workspace provision, publication-gate isolation, dependency rendering, whole-set readback, and label-last publication. Other tracker flows retain upstream behavior.
- LQY extension: before presenting or publishing, review the complete Ticket set with `codebase-design-lqy-en`, GitNexus evidence, and `simple-lqy-en`, then apply the findings.
- LQY adaptation: minimally sufficient slices cover only involved layers and necessary prefactors, not one Ticket per story, chapter, or layer. Carry relevant assumptions and input/configuration evidence limits into existing acceptance sections without new protocol fields or mandatory live sampling/deployment per Ticket.
- Confirmed-scope policy: prioritize the simplest runnable core slice. Review and decomposition cannot turn unconfirmed security/access-control requirements into prefactors, blockers or acceptance criteria. Missing prerequisites that make the current goal infeasible must return to discussion before slicing or finalization, not be silently omitted or added.
- LQY verification note: Tickets do not copy the spec "not yet run for real" line or validation status, and do not require extra states, checks or fallbacks because of it.

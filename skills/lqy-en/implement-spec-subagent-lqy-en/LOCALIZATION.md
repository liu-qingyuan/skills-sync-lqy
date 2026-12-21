# implement-spec-subagent-lqy-en localization

- Upstream skill: `implement-spec`
- Upstream path: `upstream/mattpocock/skills/engineering/implement-spec`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/implement-spec-zh`
- Translated from: `skills/matt-lqy-core/implement-spec-subagent-lqy` (Chinese LQY installable)
- LQY English installable path: `skills/lqy-en/implement-spec-subagent-lqy-en`
- Source commit (original import): `49dd158d1076134a641b33efb035946536778336`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18`
- Policy: optional subagent execution after user authorization, which an authorized parent may pass to workers; Ralph remains default. Unlike upstream's mandatory private worktrees, the user picks one of three workspace modes before the first dispatch: automatic on the current branch, automatic on a new working branch/worktree, or a private worktree per worker (upstream-like). Automatic modes may share a checkout for disjoint small tasks; shared-checkout rules live in `SHARED-WORKTREE.md` and load only when a checkout is shared. Read-only helper delegation stays within scope and review budget. Reuse the frozen Git/blocker contract, per-Ticket TDD and bounded review of a Ticket or explicitly authorized delivery batch; shared writes stop before snapshot validation and delivery. One integrator handles default first-time Feature-gate installation after full tests and before review unless the project explicitly opts out, includes the new assets in the delivery snapshot, and pushes/closes issues. No new dispatcher, automatic reset, recursive implementation or destructive cleanup.
- Ticket adaptation: delegated workers may update their own Ticket body/comments within the parent Spec. The integrator handles pause labels and coordinates only that Ticket and downstream dependents; independent Tickets continue. Resume after the human decision and any required Spec revision, retaining fresh-worker dispatch.

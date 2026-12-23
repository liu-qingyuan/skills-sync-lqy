---
name: implement-lqy-en
description: "Implement one Ticket that was specified or dispatched under authorization, following TDD at public Seams, a budgeted two-axis review and single-context stop rules."
---

Implement one Ticket specified by the user, or dispatched by an implementation flow the user has authorized. When given a number or URL, first fetch the full body, labels and comments per the tracker contract, and state the title; if the reference is ambiguous, ask. If the parent spec still needs splitting, prompt the user to run `$to-tickets-lqy-en` first or name a child Ticket; do not publish or start a loop automatically.

Before implementing, satisfy `$mermaid-gate-lqy-en` for the current Ticket. When the Ticket changes a Module, Interface, Seam or knowledge ownership, use `$codebase-design-lqy-en` first; otherwise do not load a full design review just for process. Wherever possible, read and follow `tdd-lqy-en`'s `SKILL.md` at the agreed seams; keep the Seam already confirmed in the spec, and ask only about real ambiguity. Run focused tests during implementation and the related full test suite after finishing; in same-worktree parallel work, workers run only non-interfering focused tests, and the full suite and shared builds are run centrally by the integrator.

Reuse the assigned workspace by default. Do not create extra worktrees just for investigation, tests or review. Keep scratch scripts and drafts in a fresh per-Ticket temporary directory outside the repo. Note paths and purposes at creation time, plus the owning Ticket and branch for temporary worktrees. No separate manifest file is needed.

## No defensive code

Implement only the user-visible behavior the Ticket requires. Do not add guards, fallbacks, `try/except`, token/version checks or "unverified / unknown" states for hypothetical scenarios; validate only at system boundaries (user input, external APIs), trust internal code and framework guarantees directly, and let errors throw or surface explicitly. Why: defensive code is a side effect that grows the maintenance surface, masks real errors and leaves the project stuck at "technically done, never run for real". Verification status goes in the delivery comment, not in code, README or product state.

## Adjusting during implementation

When there is a linked parent Spec, first read its full body and the related decision comments, and treat its goals, scope, Contract, acceptance and confirmed trade-offs as the governing basis. Judge impact by whether a commitment changes, not by "the Spec text was not edited"; without a parent Spec, keep to the scope the user authorized and do not invent a Spec.

- **Spec unchanged**: you may add to or revise the current Ticket's description, implementation plan and refined acceptance on your own, briefly record the facts and the reason for the adjustment on the corresponding issue, then continue; no need to ask for human approval again. You cannot weaken the parent Spec's commitments or change the frozen Git contract.
- **Spec change needed**: pause the current Ticket and the later tasks that depend on it, keep the state and unfinished status, and record the inconsistency, impact and open decisions; do not modify the parent Spec yourself, and do not route around it by changing the Ticket. Independent Tickets of the same Spec can continue; do not freeze the whole Spec.
- **Record the pause**: the single-ticket delivery owner or the integrator keeps the current issue open, removes `ready-for-agent` and adds the existing `needs-info`. Later dependents keep their open blocker relationships; do not bulk-change the state of independent tickets, and do not add labels or a publication gate. A delegated worker immediately notifies the integrator to handle the pause state and later dependents.
- **Resume**: once the human decision is clear, the needed Spec revision has landed and the current Ticket is aligned, reread the current Spec, Ticket and decision comments, then restore the ready state and the originally authorized implementation; changing the Ticket or restoring labels alone cannot substitute for the Spec decision. Redispatch still uses a new implementation agent and does not automatically start a new loop.

## Delegated worker

Same-worktree parallel work must first name a single integrator and disjoint write files. Only the integrator may install hooks, change shared config or perform final Git/issue delivery.

When the main flow already has implementation authorization, has explicitly dispatched this ticket and has agreed that the integrator closes out, check the task, workspace and write scope, implement with TDD and verify with focused tests. You may delegate read-only verification within this ticket's scope; do not split off further implementation, expand scope or bypass the review budget.

You may update the current Ticket's body and comments per "Adjusting during implementation"; changes to the agreed write split or shared resource use are coordinated by the integrator first. In a shared workspace, do not touch Git/the index; hand back the actual files and evidence; on a private branch in an independent worktree, commit locally only, and also hand back the starting point and commit SHA; no remote upstream is required. Review, push and issue close-out are performed by the integrator, and this contract overrides the corresponding delivery steps in `DELIVERY.md`. When too large or failed, hand back the state and unfinished status; do not change labels or close the issue yourself. Direct single-ticket use, and Ralph workers without a separate integrator, are delivery owners and complete review and delivery per the next section.

## Delivery by role

- **Delegated worker**: hand back this Ticket's files, readiness, focused verification evidence and temporary resource details. Do not remove workspaces or perform final delivery; you need not read `DELIVERY.md`.
- **Single-ticket delivery owner or integrator**: after the related full tests and before entering formal review, you must read and follow [DELIVERY.md](DELIVERY.md), handling Feature current facts, the two-axis review, Git/issue close-out and post-delivery cleanup. Records and gate assets produced by first enablement must be included in the delivery snapshot before review.

When Oversized work has a complete green increment to deliver, the delivery owner reads the same file.

## Oversized Stop

If the implementation has outgrown one fresh context, or the broad review exposes many cross-module findings, stop expanding. Commit an increment that is behaviorally complete with passing tests, record the remaining split and keep the issue open; do not add harnesses, abstractions or reviewers to force convergence.

Follow the language convention in `docs/agents/issue-tracker.md`. For multi-line comments prefer a heredoc with `gh api repos/{owner}/{repo}/issues/<N>/comments -F body=@-`.

# Review and delivery

Read and follow this only as the single-ticket delivery owner or the integrator, after the related full tests finish and before entering formal review; Oversized work with a complete green increment to deliver closes out the same way. Delegated workers hand back results per `SKILL.md` and do not perform final delivery.

## Feature current facts

The Feature gate is on by default. Read the installed setup skill's `feature-docs.md`, and check the project's `docs/agents/feature-docs.md` (if any) for additional conventions and an explicit opt-out decision; if it is missing, create it from the template. A legacy note that only says "not enabled" does not block the default flow; no authorization marker or prior setup run is required:

- If the project has explicitly opted out, respect that decision; otherwise, when `.feature-docs/run` exists, maintain the capabilities related to this task; this does not replace tests or the two-axis review.
- When not yet enabled, and a real capability with passing business tests exists, the single-ticket delivery owner or the integrator completes first enablement per that document before entering the two-axis review; records and gate assets are included in this review and delivery, without rerunning the full setup.
- When there is no real capability yet or tests do not pass, defer and do not install early; once the conditions are met, delivery picks it up directly without asking for activation again.

## Review

After verification, read and fully follow `$code-review-lqy-en`'s `SKILL.md` at its actual path in the skills list; do not assume a `Skill` tool exists. The fixed point, two-axis reviewers, blocking criteria, focused closure, call budget and stop rules all come solely from that skill; once review and gates pass, continue to complete the Ticket.

## Git and issue delivery

- Complete: in projects with the records gate enabled, first pass `check --staged`, and after commit pass `check --ref HEAD`; then push, comment the hash, verification results and summary, and close the issue.
- Oversized or a complete increment: sync the current capability and what remains; after passing the enabled records gate, commit/push, comment what was completed and a split proposal, and do not close the issue.
- No upstream: stop and ask the user to confirm; do not create a remote branch.

## Reclaim temporary resources

After verification and push succeed and issue closure is confirmed, the delivery owner reclaims resources from the creation notes for that Ticket. Do not wait for the batch or repeat the code `$clean` pass. Preserve the workspace on pause, failure, Oversized stops or user request. Only reclaim temporary resources created in this run with clear ownership and no remaining users:

- Remove expendable temporary files by exact path, then empty directories. Keep deliverables, verification evidence and recovery material. Never sweep by name or directory.
- Temporary worktrees: wait for the relevant agents and processes to exit. From outside, use `git worktree list --porcelain` to verify path, branch, reported HEAD and unlocked state. Require `git merge-base --is-ancestor <HEAD-SHA> <SHA-pushed-to-target>` to succeed and `git -C <path> status --porcelain --untracked-files=all --ignored` to succeed with no output. Only then run `git worktree remove -- <path>` and recheck the list. Keep pre-existing, shared-in-use, `## Git` target and Ralph workspaces. Do not delete branches.

Report what was removed and any retained paths and reasons on skips or errors. Never force removal, use `git clean` or roll back delivery.

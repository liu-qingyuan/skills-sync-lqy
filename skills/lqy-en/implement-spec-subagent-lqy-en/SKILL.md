---
name: implement-spec-subagent-lqy-en
description: Implement an authorized Spec safely in parallel with subagents; the user chooses the workspace mode before starting, and a single integrator verifies delivery. Ralph remains the default entry point.
disable-model-invocation: true
---

# Implement a Spec with subagents

Run after the user authorizes parallel implementation of the Spec; a main flow that has taken over that authorization may also dispatch it, without requesting authorization again per ticket. Prefer determining the approved Spec from the current conversation; ask for the issue number or URL only when it cannot be determined uniquely. Confirming a plan or publishing Tickets is not authorization to implement; do not consume the same batch of tasks as another implementation flow or start another scheduler nested inside. If the Spec/Tickets or tracker configuration are missing, point to the corresponding prerequisite skill, then stop.

## Parallelism

Use the subagent capability actually available in the current session, following its tool conventions to dispatch independent tasks in parallel and collect results; do not presuppose a platform, tool name or call parameters, and do not dispatch one ticket and then immediately wait on it. Dispatch one new implementation agent per Ticket, with a fresh context that does not inherit the main conversation; provide background through the Spec, the Ticket, research notes and commit pointers. When a separate wrap-up fix needs to be dispatched, also use a new implementation agent with a fresh context, without adding a fix or review phase because of it.

The main thread is the only integrator. Workers may delegate read-only verification within their ticket's scope; they do not split off further implementation, expand scope or bypass the review budget. Formal review and final delivery are owned by the integrator.

## Workspace mode

Before the first dispatch, have the user choose with one question; if the user has already specified, use that directly. Recommend the option that matches project convention. Explain that this run's temporary worktrees are reclaimed after delivery unless the user asks to keep them. Record the path, branch and owning Ticket or Spec at creation.

1. **Automatic (current branch)**: integrate in the current worktree. The integrator decides per Ticket whether a worker shares that worktree or uses an independent worktree: prefer sharing for clearly disjoint small tasks; use an independent worktree when independent commits or rolling integration are needed.
2. **Automatic (new branch)**: the integrator creates a working branch and an independent worktree from the `## Git` target and integrates there, leaving the user's current checkout untouched; otherwise the same as mode 1. Delivery is still pushed to the `## Git` target.
3. **All independent worktrees**: each worker implements in its own newly created worktree and branch, with no shared writes.

In every mode, first check the actual write files and test/build/service resources; do not assume dispatch isolates automatically, and do not rely on worktrees to eliminate shared contract or data conflicts; serialize the parts that cannot safely run in parallel. When workers share a worktree, read and follow [SHARED-WORKTREE.md](SHARED-WORKTREE.md).

## Adjusting during implementation

Workers may add to or revise the current Ticket's body and comments per "Adjusting during implementation" in `implement-lqy-en`, without requesting human approval again; changes to the division of work and shared writes are coordinated by the integrator, and labels, push and closing remain the integrator's responsibility.

On receiving a report that needs a Spec change, immediately pause the current ticket and the later tasks depending on it: stop dispatching those later tickets, and coordinate a pause of affected workers already running, keeping their state; newly found real dependencies are synced by the integrator to the corresponding Tickets, without inventing dependencies. Independent Tickets can continue, without waiting for the whole Spec or the whole batch. The integrator only keeps the current ticket open, removes it from `ready-for-agent` and adds `needs-info`; it does not change the parent Spec's requirements or global ready state; dependent tickets are blocked by the existing open blocker relationships. Only after the human decision, any necessary Spec revision and Ticket alignment, resume per the existing authorization and fresh-context dispatch rules; delivery still follows the original snapshot and workspace constraints.

## Execution

1. Read the Spec and the linked Tickets in full. `## Git` is still the final integration target, and the three fields must match between parent and children; a temporary working branch does not change the contract. Before starting, confirm that the integration worktree is clean and has the correct upstream, and that the batch has only one integrator; if you cannot confirm this, coordinate first.

2. In the integration worktree, run `scripts/check_ready_issue_unblocked.py <N>` from the installed `ralph-plan-lqy-en`, and only dispatch this Spec's open + `ready-for-agent` concrete Tickets: `0` can be dispatched, `2` is skipped, `1/3` stops. Do not claim via assignee and do not bypass the publication gate; choose a safe frontier based on real dependencies and resource risk.

3. When dispatching, give the Ticket/Spec pointers, the actual workspace, the write scope, the verified starting point and the project rules. The worker reads and follows the **delegated worker** discipline of `implement-lqy-en`: implement one ticket, TDD/focused verification, and hand back evidence. Independent worktrees may commit locally, but do not push, change labels or close issues; the current Ticket body and comment revisions described above are allowed.

4. Collect complete results and check the real changes: Ticket, actual files, temporary resource details, verification commands/results, blocker state; for independent commits, also check the branch, starting point and commit SHA. On failure or Oversized, keep the state and the unfinished status; do not blindly redispatch or expand. The integrator states the Tickets/files in this delivery and records the review fixed point; other work is not mixed into this batch.

5. The integrator **merges** independent-worktree candidates **serially**, then pins the delivery batch snapshot. First run the relevant full tests/builds, read [DELIVERY.md](../implement-lqy-en/DELIVERY.md) from the installed `implement-lqy-en`, and at this point only perform its "Feature current facts" section, with the integrator handling the default first enablement; new records and gate assets are included in this batch and the snapshot is pinned again. Then, on the same snapshot, read and follow `code-review-lqy-en`, the Feature gate and acceptance; keep its two-axis budget and stop rules. On conflicts, unclear scope or gate failure, stop delivery; do not reset/rebase/force-push.

6. Once passed, the integrator commits/pushes, comments the evidence and closes the corresponding Tickets; unverified or unpushed work cannot release dependencies. For each delivered Ticket, close only completed subagent sessions, follow "Reclaim temporary resources" in `DELIVERY.md`, then refresh the frontier and fill idle slots. Independent worktrees do not wait for the whole batch. Close the parent Spec only after all Tickets are delivered and the Spec passes overall acceptance; when open Tickets remain but there is no executable frontier, report the blocker, and do not start an unbudgeted final review.

## Close-out

Keep mode 2's temporary integration worktree across Tickets. After the parent Spec closes, note the final HEAD, return to the original workspace and apply the same cleanup rules. Report the workspace mode, target branch/HEAD, delivered and remaining Tickets, verification, cleanup and preserved state. Before resuming, check agent, Git and issue evidence; do not redispatch tickets that are still running. This skill is an execution convention; it does not provide a scheduling service or a runtime lock.

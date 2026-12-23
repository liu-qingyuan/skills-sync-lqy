# Role

You are one iteration of an autonomous loop whose job is to work through this repo's GitHub issue backlog. Previous iterations may already have made progress; later iterations will continue after you. All state lives in GitHub issues, comments and git history — read it; do not assume.

# Per-iteration preflight

1. `git symbolic-ref --quiet --short HEAD` — record the current attached branch; stop on failure.
2. `git status --short` and `git log -n 5 --oneline` — check recovery state and learn about recent work.
3. If there are uncommitted changes, first confirm whom they belong to and read the corresponding Ticket's latest state and Spec decision comments; continue the original ticket through the gate below only if it can still be implemented. While waiting on a Spec decision, do not continue automatically because of a dirty worktree; keep the worktree as is and state that the workspace is blocked. Stop if ownership cannot be determined. Never claim a new Ticket in a dirty worktree.

# Backlog

Run:

```bash
gh api --paginate \
  'repos/{owner}/{repo}/issues?labels=ready-for-agent&state=open&sort=created&direction=asc&per_page=100' \
  --jq 'sort_by(.number) | map(select((.pull_request | not) and (.title | test("^\\s*Spec\\s*:"; "i") | not)))[] | {number,title}'
```

In the listing phase read only the compact `number,title`; do not output `body` or comments here, because large bodies trigger tail truncation in the tool and drop the smallest issue numbers. Each candidate's full body and comments are read one ticket at a time in the task selection phase.

Only handle open + `ready-for-agent` issues. Ignore assignees entirely: do not read them, modify them or use them for claiming. The last `## Git` section of each candidate's body must be complete; a missing section, duplicate field or malformed format is a persistent error, so stop immediately.

# Task selection

Pick exactly one issue. Check them one by one in ascending issue number order; claim the first issue that passes the eligibility gate. For each candidate, first run `gh api repos/{owner}/{repo}/issues/<N> --jq .body` and `gh api --paginate repos/{owner}/{repo}/issues/<N>/comments --jq '.[].body'` to read the full body and the progress notes left by previous iterations.

A parent spec is not an implementation task. The backlog query already filters out issues whose title starts with `Spec:`; the gate also skips candidates whose body is still a spec template. Only concrete Tickets can be handed to `$implement-lqy-en`.

For each candidate issue, run (for `<skills-root>` see `docs/agents/agent-runtime.md`; on Windows replace `python3` with `python`):

```bash
python3 <skills-root>/ralph-plan-lqy-en/scripts/check_ready_issue_unblocked.py <N>
```

- Exit code `0`: can start.
- Exit code `1`: GitHub, git or environment blocker; stop and explain why.
- Exit code `2`: another branch, a parent spec, an open blocker or another normal not-claimable state; skip it and pick the next issue.
- Exit code `3`: Git, blocker or cross-branch dependency contract error; stop and explain, and do not go on checking later issues.

The worker only claims concrete Tickets whose `Branch` exactly matches the current attached branch. The gate verifies that `Base commit` is an ancestor of the current HEAD and rejects cross-branch blockers.

If none of the current branch's concrete Tickets can be claimed, output only:

```text
<promise><ralph-finished-no-ready-issues/></promise>
```

Apart from that, never output, quote, explain or negate this completion token (the whole line including the `<promise>` wrapper) under any circumstances. When you handled an issue, or the current branch still has follow-up work, just report the result normally; do not write "did not output a certain completion token". Other branches' backlogs do not prevent the current worker from finishing.

# Implementation

Once an implementable issue is claimed, carry out the responsibilities of `$implement-lqy-en GitHub issue #N`. Ralph only owns task selection, blocker checks and loop state; follow `implement-lqy-en` for implementation, tests, review, delivery and per-Ticket temporary file cleanup. Preserve the current branch, worktree and `.ralph/` state, locks and logs. Never sweep other iterations.

For every issue, check the current issue's Mermaid Gate per `$implement-lqy-en`. The parent Gate of the source spec cannot replace the current issue's Gate.

## Spec change pause

Handle it per "Adjusting during implementation" in `implement-lqy-en`: within the Spec, you may revise the current Ticket and record the reason; when a Spec change is needed, keep the current ticket open, remove `ready-for-agent` and add `needs-info`, record what is waiting on the Spec decision, and end implementation of this ticket. Only the current ticket and the later tasks depending on it are paused; independent Tickets can continue, later ones are skipped through the existing open blocker relationships, and you do not freeze the parent Spec or create a new publication gate.

Write the waiting note as an issue comment, not in `## Blocked by`, which only accepts references. Before resuming, reread the human decision, the current Spec and the Ticket; if the necessary revision has not landed, do not restore the ready state yourself. When the workspace is clean, you may continue with other executable tickets under the existing selection rules; when a paused ticket has left a dirty worktree, keep it and report it; do not route around it with stash, reset or a new workspace, and do not fake the no-claimable-task completion token. What ends here is implementation of this ticket, not a claim to forcibly stop the outer Ralph.

## Review stop

Each Ticket allows only one broad review (2 read-only agents) and at most one focused closure (resuming the same IDs); choose the reviewer type per `## Review` in `docs/agents/agent-runtime.md`, with no limit on reviewer rounds; the review Agent call limit is 4, and failures count. Reviewers are forbidden from GitNexus, index/graph queries, nested `Agent`, substitute reviewers, a third round or a "final review".

Only `Critical` / `High` findings with clear evidence block; "missing defensive checks, state or validation" does not count unless you can point to a real path to data corruption or a duplicated external action. A fix must be the minimal change that satisfies the confirmed acceptance; Ticket revisions already recorded within the Spec do not count as out of scope. `Medium`, `Low`, heuristic and optional hardening go into follow-ups without further investigation. Closure only verifies the original findings and does not rescan the full diff. Once blocking findings are closed and the gates pass, immediately commit/push/close.

When implementation outgrows one fresh context, or the broad review exposes many cross-module findings, commit a green complete increment and stop; comment a split proposal, keep the issue open, and replace `ready-for-agent` with `needs-triage`. Do not force convergence with more reviewers, harnesses or abstractions.

# Iron rules

- Only one issue at a time.
- The current process is already a Ralph iteration (the nesting guard variable declared in `docs/agents/agent-runtime.md` is set); never start a nested Ralph.
- Do not create PRs, a `git worktree` or new branches.
- Never handle an issue without the `ready-for-agent` label.

# Issue tracker: GitHub

This repo uses GitHub issues to track requests, specs and Tickets. Use `gh api` (REST) for all operations; `gh` fills in `{owner}/{repo}` from the current repo.

## Conventions

- **Create an issue**: `gh api repos/{owner}/{repo}/issues -f title="..." -f body="..."`. For multi-line bodies use `-F body=@<file>`, or a heredoc with `-F body=@-`.
- **Read an issue**: `gh api repos/{owner}/{repo}/issues/<number> --jq '{number, title, body, state, labels: [.labels[].name]}'` and `gh api repos/{owner}/{repo}/issues/<number>/comments --paginate --jq '.[].body'`, reading the full title, body, labels and comments.
- **List issues**: `gh api --paginate "repos/{owner}/{repo}/issues?state=open&per_page=100" --jq '[.[] | select(.pull_request | not) | {number, title, body, labels: [.labels[].name]}]'`, with appropriate `labels=` and `state=` query parameters; the REST list includes PRs, so filter on `pull_request`; read comments one by one per "Read an issue".
- **Comment on an issue**: `gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."`
- **Apply / remove labels**: `gh api repos/{owner}/{repo}/issues/<number>/labels -f "labels[]=..."` / `gh api --method DELETE repos/{owner}/{repo}/issues/<number>/labels/<label>`
- **Missing labels**: only when the user explicitly runs setup, add the missing configured labels; do not delete, rename or overwrite existing labels, and do not label issues or start Ralph along the way.
- **Close**: first post an explanation with `gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."`, and only after it succeeds run `gh api --method PATCH repos/{owner}/{repo}/issues/<number> -f state=closed`.
- **Blocking**: use GitHub's native issue dependencies: `gh api --method POST repos/{owner}/{repo}/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`. Get the database id with `gh api repos/{owner}/{repo}/issues/<n> --jq .id`; it is not the `#number` or the `node_id`. When native dependencies are unavailable, fall back to a `Blocked by` section in the body; Ralph-ready bodies must still keep the fixed contract below.
- **Count open blockers**: `gh api repos/{owner}/{repo}/issues/<n> --jq .issue_dependencies_summary.blocked_by` counts only open blockers; 0 means no open blocker.
- **Pull requests**: do not enter the issue triage state machine, do not get triage labels and do not enter the Ralph backlog; keep using the normal review flow.

Infer the repo from `git remote -v`. In a fork, `gh` may default to the upstream; before the first issue creation in each session, check the actual target with `gh api repos/{owner}/{repo} --jq .full_name`. Only publish to the target repo the user specified; if the target does not match, ask the user to confirm first, and do not mistakenly post business issues to the skill's source repo.

## Language convention

Issue titles, bodies, comments and completion summaries are written in English by default. Labels, commands, paths, code identifiers, config keys and verbatim error text keep their original tokens.

## Ralph-ready issue contract

An ordinary issue entering the Ralph backlog must be open + `ready-for-agent` and contain, at the end of its body:

```markdown
## Blocked by

- #<issue-number>, or `None — can start immediately`

## Git

- Branch: `<target-branch>`
- Base branch: `<base-ref>`
- Base commit: `<full-40-character-sha>`
```

- For multi-Ticket work, `to-spec-lqy-en` establishes the parent spec contract and `to-tickets-lqy-en` copies it verbatim; ordinary issues get their contract directly from `triage-lqy-en`.
- When `Branch` is not specified, use the current attached branch of the worktree containing the producer's `--repo`; if it has a remote upstream, that is the default Base branch, falling back to the remote default only when the upstream is missing or HEAD is detached. The resolver pins the full Base commit after fetching; it does not automatically generate or choose some other feature branch.
- `ready-for-agent` must be applied last: verify the body, agent brief, Git contract and worktree first, then publish the ready state.
- `to-spec-lqy-en`, `to-tickets-lqy-en` and `triage-lqy-en` use the shared resolver, validator and provisioner of the installed `ralph-plan-lqy-en`; stop if that dependency is missing.
- Ralph publication and eligibility ignore assignees entirely; they do not read or modify them, and do not use assignee claims. The separate Wayfinder assignee convention below is unaffected.
- Ralph only consumes Tickets for the current attached branch, and within the branch picks the first task, in ascending issue number order, that passes the eligibility gate.
- When the current branch has no claimable Ticket, only that branch's worker finishes; other branches' backlogs do not prevent completion.
- A missing, duplicate or malformed Git contract is a persistent contract error; the worker must stop and report it, not silently skip it.

## Branch worktree

- The main branch reuses the main worktree; an explicit non-main branch uses its own worktree, found through the exact branch worktree registry.
- Provisioning only allows plain creation and fast-forward pushes; it does not reset, rebase, force-push, overwrite, change paths at random or clean up automatically.
- Each worktree uses its own `.ralph/` state and OS file lock; after completion, keep the branch, worktree and local state until a maintainer explicitly merges or cleans up.

## Optional subagent implementation

After the user authorizes parallel implementation, the main flow may dispatch `implement-spec-subagent-lqy-en`. The parent/child Git and blocker contracts still point at the final integration target; the workspace is chosen per project convention, and a temporary working branch does not change the contract. Shared-worktree workers do not touch Git/the index; independent worktrees may commit locally; final review, verification, push and closing are owned by a single integrator. Close out only after shared writes have finished or coordination has paused; do not release dependencies early or consume the same batch of Tickets as Ralph.

## When a skill says "publish to the issue tracker"

Create a GitHub issue. If it will enter the Ralph backlog, first satisfy the contract above and use that skill's publication gate.

## When a skill says "fetch the relevant ticket"

Read `gh api repos/{owner}/{repo}/issues/<number>` and its comments per "Read an issue"; first confirm it is an issue and not a PR (a response containing a `pull_request` field is a PR).

## Wayfinding operations

Used by `wayfinder-lqy-en`. Maps and Decision tickets only use wayfinder labels, never `ready-for-agent` or any other triage state, and do not enter Ralph. Cross-reference only after getting real ids; once the route is clear, publish the implementation contract separately with to-spec / to-tickets.

- **Map**: one issue labeled `wayfinder:map`, whose body holds Notes / Decisions-so-far / Fog. Use `gh api repos/{owner}/{repo}/issues -f title="..." -F body=@<file> -f "labels[]=wayfinder:map"`.
- **Child Ticket**: once the map has an id, create the child and attach it as a sub-issue with `gh api --method POST repos/{owner}/{repo}/issues/<map-id>/sub_issues -F sub_issue_id=<child-db-id>`. When that is unavailable, use a task list with the real child ids, and reference the real map id in the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`); do not write placeholder links. Once claimed, assign the Ticket to the dev driving it.
- **Blocking**: see Blocking under Conventions above. A Ticket is unblocked only once every blocker is closed.
- **Frontier query**: list the map's open children (items with `state == "open"` in `gh api repos/{owner}/{repo}/issues/<map-id>/sub_issues`, or the map's task list), drop items with an open blocker (see "Count open blockers", or an open issue in the body's `Blocked by` line) or with an existing assignee; the first in map order wins.
- **Claim**: `gh api repos/{owner}/{repo}/issues/<n>/assignees -f "assignees[]=$(gh api user --jq .login)"`; this is the session's first write.
- **Resolve**: `gh api repos/{owner}/{repo}/issues/<n>/comments -f body="<answer>"`, then `gh api --method PATCH repos/{owner}/{repo}/issues/<n> -f state=closed`, then append a context pointer (gist + link) to the map's Decisions-so-far.

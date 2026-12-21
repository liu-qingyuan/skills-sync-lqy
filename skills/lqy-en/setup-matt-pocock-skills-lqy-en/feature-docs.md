# Feature records

- When enabled, first run `./.feature-docs/run list` and expand only the relevant pages; when recovering from an interruption, use `check` to find stale records, and do not stamp them automatically.
- `docs/features/<feature>.md` holds only current facts: edit the existing page; do not create new pages per patch or append logs. Git keeps history; Issues keep task progress.
- Use a Markdown H1 for the title; the body describes purpose and limits, and keeps non-empty `## Current behavior` and `## Limitations and remaining work` sections. The JSON holds only `paths` (real relative globs for the related source and tests) and `fingerprint` (a tool-maintained fingerprint of the confirmed version; it does not mean code review). The legacy format is still accepted and is not rewritten automatically.

## Parallel work in the same worktree (independent small tasks)

- Before dispatching, name a single integrator, and each worker's disjoint set of files it actually writes and record pages; `paths` is a reference, not a write lock. The same page, shared contracts/styles/config or other shared files are owned by one person; do not assume independence because "the module names differ".
- Workers change only their own code, tests and pages, and run focused tests with no shared artifacts; only workers in an enabled project additionally run `review <feature> --confirm`. Workers in a project pending enablement only hand back readiness evidence, and the integrator picks it up. Other unfinished pages do not block independent review in an enabled project; global list/check may still fail, and nobody edits or stamps someone else's page.
- Only the integrator changes the shared index and install/scope config, does commit/push/issue closure, and runs the full suite and shared build/server tests. Workers do not add/reset/stash/checkout and do not use `review --staged`; when they need a shared file they hand it back to the integrator for serial handling, and do not create another branch or worktree.
- The integrator stages only complete files approved for delivery, checks `git diff --cached --name-only` and the staged diff content, then delivers per the flow below; other people's unstaged changes are not mixed into the commit. The records gate is not write isolation or a scheduler.

## Delivery (single task or the designated integrator)

Run the project's existing tests and check the facts, then:

```bash
./.feature-docs/run review <feature> --confirm
# Stage code, tests and pages together; when the index must be bound, review can take --staged.
./.feature-docs/run check --staged
# After commit:
./.feature-docs/run check --ref HEAD
```

review does not stage automatically and does not replace tests. pre-commit checks the index, pre-push checks the actual tip; on failure, fix it first and do not report delivery as complete.

## First enablement and deferred pickup

The Feature gate is on by default and needs no separate activation or authorization marker; setup and authorized implementation delivery both follow this rule. An explicit opt-out decision takes precedence; the legacy "not enabled" state is not an explicit opt-out. Read-only investigation or merely syncing skills does not install hooks.

- When there is no real capability yet, or business tests do not pass, defer: do not create fake capability records and do not install hooks; once the conditions are met later, pick it up directly without rerunning setup.
- When a real capability exists and business tests pass, the single-ticket delivery owner or the integrator completes first enablement before entering the two-axis review. Workers only hand back the capability, file scope and test evidence; they do not install hooks or change shared config.
- Only locate the installed setup skill's tooling and templates; do not run the full setup or change GitHub labels. Tooling/templates are relative to that skill directory, project data relative to the current delivery worktree; create or update project docs from the current templates, keeping additions and explicit opt-out decisions. If the tooling is missing, report the blocker; do not guess paths or claim it is enabled.
- Choose source and test globs for just the one real capability in this change, check the facts, create the record from the template, then install, run `review <feature> --confirm`, `list` / `check`, and check `core.hooksPath`; include the record and gate assets in this change's review and delivery checks, and do not backfill history.
- On a hooks/asset conflict, report not enabled (conflict); resolve the conflict before enabling, and do not overwrite customizations or falsely claim the gate passed. Enabled projects are maintained by the existing flow; do not reset scope or automatically refresh business fingerprints.

```bash
python3 <setup-skill>/scripts/feature_docs.py --repo <project> install --scope '<code-glob>' --scope '<test-glob>'
```

`install --scope` only appends scope; run `install` from a newer setup tool to upgrade, keeping scope and business pages. Records do not go in `.agents/skills/`; gate assets are committed with the project, not ignored. After a clone, `./.feature-docs/run install` restores the hooks. The project's own pre-commit checks go in an executable `.githooks/pre-commit` (committed with the project, not managed by the gate): after the gate check passes, the managed pre-commit runs it next, and a failure likewise rejects the commit; do not change the managed assets under `.feature-docs/` for this. Only put checks there that read staged content only, finish within a few seconds and target problems that have actually occurred; slow checks such as the full test suite and guards for hypothetical scenarios do not belong there.

Windows: replace `python3` above with `python`; `./.feature-docs/run` is a `/bin/sh` script, so run it in Git Bash (PowerShell cannot run it directly). Hooks run under the sh bundled with Git for Windows; the file system does not record the executable bit, so `install` stages the gate assets as `+x` to keep them executable after a clone on other platforms.

It only guarantees references, ownership and version binding within the declared scope; it does not judge whether prose is true, run business tests or hard-limit issue closing; hooks can be bypassed. Managed links are rejected, unrelated links are not expanded, and Git-ignored untracked files are not managed. Exit codes `0/1/2`: consistent / missing, stale or conflicting / invocation environment error; check is read-only.

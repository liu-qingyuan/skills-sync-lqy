---
name: to-spec-lqy-en
disable-model-invocation: true
description: Turn an existing discussion into a minimally sufficient spec and publish it to the project issue tracker; no re-interviewing.
---

**Minimally sufficient**: synthesize the existing discussion and code facts, and write only information that affects scope, trade-offs, or acceptance. Do not aim for length or story count. Stop expanding once it is enough to decide and accept; clarify critical gaps first, without re-interviewing or filling in unknown facts.

The first version runs the confirmed core path end to end; do not complete the system for completeness' sake. Scope is what the user explicitly asked for or confirmed when asked. New requirements such as security, authentication, or moderation are not added by default unless confirmed, and are not written into the solution, stories, decisions, or acceptance.

The issue tracker and triage label vocabulary should already be provided; if not, tell the user to explicitly run `$setup-matt-pocock-skills-lqy-en`.

Issue titles, bodies, comments, and completion summaries are written in English by default. Labels, commands, paths, code identifiers, config keys, and verbatim error text keep their original tokens.

## Process

1. Consult code, tests, the project glossary (`GLOSSARY.md` by default for new projects), and relevant ADRs as needed; reuse the domain vocabulary and do not automatically rename an old CONTEXT. Look up facts yourself; only ask the user about real ambiguity. If you have found a necessary condition for the current goal that is not yet confirmed, state the specific evidence and discuss it before drafting the solution.

2. Identify the test seams and verify them with the user: prefer existing, highest-level locations, as few as possible (ideally 1); when adding a new one, also place it at the highest appropriate level.

3. Decide the overall design diagram gate per `$mermaid-gate-lqy-en`, covering changes that span Tickets; it does not replace each Ticket's gate.

4. Write the parent spec from the template, titled `Spec: <short title>`; it is not a directly implementable Ticket. For sections with no content write "None" or "N/A"; do not pad the template.

5. Before giving the final solution or publishing, review and revise the draft per `$codebase-design-lqy-en`, `$gitnexus`, and `$simple-lqy-en`, checking scope, assumptions, architecture, dependencies, contracts, and verification. The review checks only the confirmed scope: restore omitted confirmed requirements and delete unsupported expansions. If you find a necessary condition for the current goal that is not yet confirmed, state the specific evidence and return to discussion; do not add it to the draft yourself, and do not silently omit the critical gap. Start at most one read-only review agent, applying `$simple-lqy-en`, that only returns review findings and does not modify files or implement.

6. If the target is GitHub and this spec will produce Ralph `ready-for-agent` Tickets, use the installed `ralph-plan-lqy-en` to establish the Git contract. If that dependency is missing, stop; do not parse Markdown yourself or guess Git state. `<skills-root>` is the root directory of the installed skills, see `docs/agents/agent-runtime.md`; if that file is missing, use the parent directory of where this skill actually lives.

   Resolve the contract first (on Windows replace `python3` with `python`, likewise below):

   ```bash
   python3 <skills-root>/ralph-plan-lqy-en/scripts/resolve_spec_git.py \
     --repo <exact-worktree-root of the current workspace> \
     [--branch <target branch explicitly specified by the user>] \
     [--base-branch <remote/base explicitly specified by the user>]
   ```

   - Explicit `Branch` / `Base branch` take precedence.
   - Before resolving, check the current workspace with `git rev-parse --show-toplevel` and `git symbolic-ref --quiet --short HEAD`; `--repo` must be the root of the worktree containing the current workspace, and must not be replaced with the primary/main worktree.
   - When `Branch` is not explicitly specified, use the worktree's currently attached branch. If that branch has a remote upstream, an unspecified `Base branch` uses the upstream; without a remote upstream, fall back to the remote default. Only a detached worktree falls back to the remote default for both.
   - The resolver fetches the base ref and returns the full `Base commit`; the branch, worktree, and upstream are provisioned together by the publisher in the next step.
   - Stop on any state that cannot form a deterministic contract, such as no usable remote upstream/remote default, no remote, or a branch collision.

   Render the resolver output as the body's single `## Git`, and make sure it is the body's last section. The parent spec does not include `## Blocked by`:

   ```markdown
   ## Git

   - Branch: `<branch>`
   - Base branch: `<base_branch>`
   - Base commit: `<base_commit>`
   ```

7. A GitHub Ralph-ready parent spec must be published through this skill's publisher. First write the full body to a body file, then run:

   ```bash
   python3 <skills-root>/to-spec-lqy-en/scripts/publish_spec_issue.py \
     --repo <repo-path> \
     --title "Spec: <short title>" \
     --body-file <spec-body-file>
   ```

   All of the publisher's `gh` and shared script calls are bound to the target repository given by `--repo` and do not depend on the caller's cwd. It first checks the template and Git contract, then calls the shared provisioner to create or reuse the exact branch's sibling worktree and upstream; if provisioning fails, no issue is created. It then creates the issue **without** `ready-for-agent`, reads it back and re-validates, and only then applies `ready-for-agent`. Successful output includes `workspace.path`; subsequent work uses that exact worktree.

   Linked worktrees automatically share Git config and ignore rules. The provisioner also copies an ignored/untracked `.codex/config.toml` regular file from the source worktree to the same path in the target; tracked config is still checked out by Git. It does not copy other ignored content, does not overwrite differing config, and does not follow symlinks.

   Afterwards, start a new Codex session from `workspace.path` and trust that worktree so project MCP loads; `xcrun mcpbridge` reconnects to the current Xcode in the new session. Do not copy Codex trust, Xcode PID, or session ID.

8. LQY stays GitHub Issues-only and does not silently switch to PRs or a local Markdown tracker; GitHub records that explicitly will not enter the Ralph backlog are not required to have `## Git` and do not call the publisher above.

9. When done, only remind the user that the next step is to invoke `$to-tickets-lqy-en`, then stop; do not automatically split into Tickets or implement.

<spec-template>

## Problem Statement

The user's problem, current impact, and successful outcome; distinguish facts from critical business assumptions.

## Solution

The minimal solution from the user's perspective, and key trade-offs.

## User Stories

The minimal complete scope needed for the core goal; do not aim for length. For technical maintenance, describe the behavior being protected; do not invent stories.

1. As a <actor>, I want <capability>, so that <benefit>.

## Implementation Decisions

List only confirmed module responsibilities, interfaces, schema/API/interactions, and architectural trade-offs. Where relevant, explain reasonable parallelism, shared contracts, and reasons for serialization; do not split modules for the sake of parallelism. The execution approach is left to the implementation stage.

Do not write specific file paths or code; only when a prototype's state machine, schema, type shape, etc. is more precise than prose, inline the decision snippet and note its source; do not include demos.

## Testing Decisions

List as needed:

- External behavior, contracts, and failure paths of the public seam; cite existing test precedents, do not test implementation details.
- Criteria for critical business assumptions, and whether they are verified with synthetic, replayed, or real samples.

Verification status is not written into each acceptance item, nor turned into product state, fields, validation, or copy; parts not yet run for real are noted in a single line at the end of Further Notes.

## Mermaid Gate

Record the parent gate decision: when needed, embed or link the current/target Mermaid diagrams; when not, explain why.

## Out of Scope

Describe what is outside the scope of this spec.

## Further Notes

Only add omitted information that affects implementation or acceptance; otherwise write "None". A final line "Not yet run for real: ..." may list parts not yet run against a real environment or data; omit it if there are none.

</spec-template>

A GitHub Ralph-ready spec appends a single, final `## Git` after the template content; do not insert it in the middle of the template.

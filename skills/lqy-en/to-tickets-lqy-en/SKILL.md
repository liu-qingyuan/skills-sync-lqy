---
name: to-tickets-lqy-en
disable-model-invocation: true
description: Split an existing plan, spec, or conversation into minimally sufficient, independently verifiable Tickets, declare real dependencies, and publish them to the issue tracker.
---

# To Tickets

Split an existing plan into **minimally sufficient** tracer-bullet Tickets: each Ticket has one observable outcome and real blocking edges. Do not aim for count or length, and do not copy the whole spec.

The first version runs the confirmed core path end to end; split only the simplest runnable loop, and do not make a complete system the acceptance target. Scope is what the user explicitly asked for or confirmed when asked. New requirements such as security, authentication, or moderation are not added by default unless confirmed.

The issue tracker and triage label vocabulary should already be provided; if not, tell the user to explicitly run `$setup-matt-pocock-skills-lqy-en`.

Issue titles, bodies, comments, and completion summaries are written in English by default. Labels, commands, paths, code identifiers, config keys, and verbatim error text keep their original tokens.

## Process

### 1. Gather context

Start from the conversation; when a spec, issue, or URL reference is given, read its full body and comments.

If the target is GitHub and the Tickets will enter the Ralph `ready-for-agent` backlog, you must reference a parent spec whose title starts with `Spec:` and whose body ends with a valid `## Git`. If there is no parent spec, stop and ask for `$to-spec-lqy-en` to be run first; do not invent a Git contract from the conversation or the current checkout.

### 2. Explore the codebase

Consult the current code, project glossary, and relevant ADRs as needed, and reuse the domain vocabulary; identify only prefactors that truly block the current slice. If you find that the parent spec omits a necessary condition for the current goal, state the specific evidence and return to discussion first; do not split Tickets first and add constraints later.

### 3. Draft vertical slices

Split the work into **tracer bullet** Tickets.

<vertical-slice-rules>

- Each Ticket has one observable outcome and cuts only through the layers actually involved; schema/API/UI are not mandatory.
- Refine only the confirmed scope; do not package unconfirmed new requirements as necessary prefactors, blockers, or acceptance criteria.
- Independently demoable or verifiable; narrowly verify critical business assumptions that affect the solution first, and do not lock in implementations that depend on their outcome ahead of time.
- Each Ticket fits in a fresh context window.
- Do not split mechanically by user story, section, or technical layer; merge duplicated work, and keep the necessary contracts, failure behavior, and tests.
- Only necessary prefactors; if it can be completed along with the slice, do not split it into its own Ticket. Only what must be done first is a blocker.

</vertical-slice-rules>

Acceptance reuses existing constraints and only states this Ticket's user-visible outcome; clarify critical gaps first. Do not copy the spec's "not yet run for real" note or verification status into Tickets, and do not use it to require extra states, checks, or fallbacks.

Mark the real **blocking edges**; do not create dependencies from numbering or publication order. Having no blocker does not mean it is safe to run concurrently.

Within vertical slicing and independent acceptance, identify **reasonable parallelism**: check shared contracts, shared writes, and database/build/test conflicts, and record risks in the existing `What to build` without adding new contract fields. During implementation, still check the actual files and resources; do not slice horizontally by technical layer for the sake of parallelism.

**Wide refactor exception:** when a mechanical change affects many call sites and cannot keep vertical slices green, use **expand-contract**: first let the old and new forms coexist, then migrate in batches by blast radius (package/directory), and finally delete the old form. One Ticket per batch, each depending on expand; contract depends on all migrations, and CI stays green for each batch. If even a single batch cannot stay green, the batches share an integration branch, a final integrate-and-verify Ticket depends on all batches, and green is only promised at final acceptance.

### 4. Design diagram gate

Decide and apply `$mermaid-gate-lqy-en` separately for each Ticket. Here you judge that Ticket's own local change; if the source spec already has a parent Mermaid Gate, do not treat it as this Ticket's gate.

### 5. Final design review

Before presenting the Ticket plan or publishing, review and revise the draft per `$codebase-design-lqy-en`, `$gitnexus`, and `$simple`, checking scope, assumptions, architecture, dependencies, contracts, and verification. The review checks only the confirmed scope: restore omitted confirmed requirements and delete unsupported expansions. If you find a necessary condition for the current goal that is not yet confirmed, state the specific evidence and return to discussion; do not add it to the draft yourself, and do not silently omit the critical gap. Start at most one read-only review agent, applying `$simple`, that only returns review findings and does not modify files or implement.

### 6. Quiz the user

Present the proposed split as a numbered list. For each Ticket show:

- **Title**: a short, descriptive name
- **Blocked by**: which other Tickets must be completed first (if any)
- **What it delivers**: the Ticket's observable outcome or the critical assumption it verifies
- **Mermaid Gate**: the Ticket's decision per `$mermaid-gate-lqy-en`
- The frontier that can run in parallel, and the dependency or resource reasons that require serialization

Verify granularity, real dependencies, and merges/splits, and iterate until the user approves.

### 7. Publish Tickets to the configured tracker

Publish the approved Tickets. **How to publish** depends on the tracker configured by `$setup-matt-pocock-skills-lqy-en`; the Ticket content is the same, only the representation of blocking edges differs:

- **Local file** → write a `tickets.md` at the repository root with all Tickets in dependency order (blockers first), with each Ticket's `Blocked by` listing the titles it depends on. Use the file template below.
- **GitHub Ralph-ready** → you must use the Git-bound Ticket-set publisher below; do not create them one by one by hand or apply `ready-for-agent` early.
- **Other real issue trackers, or GitHub work that explicitly will not enter the Ralph backlog** → create each Ticket in dependency order. Use native blocking / sub-issue relations when the platform has them; otherwise list the blocking issues in each Ticket's `Blocked by`. Apply triage labels per the tracker's own conventions.

Do not close or modify any parent issue.

#### GitHub Ralph-ready Ticket set

Put new body files and the manifest in a fresh temporary directory outside the repo. Only after the whole set is published and the publication gate is closed, remove your own temporary drafts and the empty directory. On failure or pause, keep them and report the path. Leave user-supplied files and the provisioned target worktree alone.

First prepare a Markdown body file for each Ticket. The draft contains only the following three unique, ordered, non-empty sections; do not write `## Parent`, `## Blocked by`, or `## Git` — these durable contracts are generated by the publisher:

```markdown
## What to build

...

## Acceptance criteria

- [ ] ...

## Mermaid Gate

The Ticket's decision per `$mermaid-gate-lqy-en`, and any diagrams required.
```

Then create a JSON manifest. `tickets` must be in dependency order; blockers within the same set use an earlier Ticket's `id`, and existing same-branch blockers use `#<issue-number>`:

```json
{
  "tickets": [
    {
      "id": "contract",
      "title": "Establish public contract",
      "body_file": "contract.md",
      "blocked_by": []
    },
    {
      "id": "consumer",
      "title": "Wire up contract consumer",
      "body_file": "consumer.md",
      "blocked_by": ["contract", "#123"]
    }
  ]
}
```

Run the publisher (`<skills-root>` is the root directory of the installed skills, see `docs/agents/agent-runtime.md`; if that file is missing, use the parent directory of where this skill actually lives; on Windows replace `python3` with `python`):

```bash
python3 <skills-root>/to-tickets-lqy-en/scripts/publish_ticket_set.py \
  --repo <repo-path> \
  --parent <parent-spec-issue-number> \
  --manifest <tickets-manifest.json> \
  [--allow-base-drift]
```

The publisher owns the whole transaction:

- Reads back the open parent spec and validates its single, final `## Git` with the shared contract validator from `ralph-plan-lqy-en`.
- Reads the parent spec's existing child Tickets, accepting both the old `#number` and the new `title — #number` Parent forms; renaming the parent title does not change child Ticket ownership. If ready child Tickets already exist, they confirm the frozen contract, and the parent spec and all existing child Tickets must be fully consistent. Without ready child Tickets, the parent spec's current contract is used.
- Validates that every external blocker has a valid Git contract and that its `Branch` exactly matches the frozen contract; on the same branch, a different `Base branch` or `Base commit` may still form a dependency. Cross-branch blockers and unknown or out-of-order internal blockers stop before any write.
- Calls the shared provisioner to fetch `Base branch`, check base drift, and create or reuse the branch/worktree/upstream. If provisioning fails, no Ticket is created.
- First creates a same-branch publication gate issue without the ready label, then creates all Tickets without the ready label in dependency order; the publisher generates `## Parent` with the parent issue's title and reference, `## Blocked by` containing the publication gate and real dependencies, and the final `## Git`.
- Reads back and validates the titles, bodies, open state, Mermaid Gate, and Git contract of the gate and the whole Ticket set; only after everything passes does it apply `ready-for-agent` in reverse dependency order and read back to confirm.
- Once all ready states are confirmed, it first posts a separate comment and, only after that succeeds, closes the publication gate so the whole frontier becomes claimable at once. Any create, readback, label, label rollback, or comment API failure leaves the gate open; even if some Tickets already carry the ready label, Ralph skips them because of the open gate.

If the provisioner reports `base drift`, stop and show the user the recorded old SHA, the new remote SHA, and a summary of the relevant commits, and wait for an explicit choice. To keep the old SHA, after explicit user approval rerun the publisher from scratch with `--allow-base-drift`; that path still only accepts a target branch that is clean, a base ancestor, and in sync with upstream/remote. To use the new SHA, first have the user explicitly approve updating the parent spec's `Base commit`, then re-validate from scratch without the flag. Do not silently refresh the parent spec, and do not bypass the drift gate by default.

When the worktree is dirty, handle only changes authorized for this stage, verify and commit/push them, then rerun the publisher; do not use this to implement Tickets or take over other business changes. If it cannot be handled within that scope, stop and ask the user; stash, reset, `git clean`, or a temporary workspace to bypass the gate are forbidden.

On partial creation, readback, or label failure, the publication gate stays open and none of the created issues are claimable; some Tickets may already carry `ready-for-agent`. Do not manually close the gate, add labels, or close/modify the parent spec. After fixing the cause, re-plan how to handle these draft issues to avoid duplicate publication.

<tickets-file-template>

# Tickets: <short name of the work>

A one-sentence summary of what these Tickets build. Reference the source spec, if any.

Work the **frontier**: any Ticket whose blockers are all complete. For a purely linear chain, that is top to bottom.

## <Ticket title>

**What to build:** Describe this Ticket's observable behavior or the critical assumption it verifies, referencing relevant constraints; do not write a layer-by-layer implementation list.

**Blocked by:** Titles of other Tickets blocking this one, or `None — can start immediately`.

**Mermaid Gate:** Record this Ticket's decision per `$mermaid-gate-lqy-en`; when a diagram is needed, include or link the current/target diagram, otherwise explain why not.

- [ ] The observable outcome this Ticket requires and its verification conditions.

## <Ticket title>

...

</tickets-file-template>

<issue-template>

## Parent

The parent issue's title, followed by its reference on the issue tracker, e.g. `Support bulk user import — #123`.

## What to build

Describe this Ticket's observable behavior or the critical assumption it verifies, referencing relevant constraints; do not write a layer-by-layer implementation.

## Acceptance criteria

- [ ] The observable outcome this Ticket requires and its verification conditions.

## Mermaid Gate

Record this Ticket's decision per `$mermaid-gate-lqy-en`. When a diagram is needed, include or link the current/target diagram; otherwise explain why not.

## Blocked by

- A reference to each blocking Ticket, or `None — can start immediately`.

</issue-template>

Do not write specific file paths or code; only when a prototype's state machine, schema, type shape, etc. is more precise than prose, inline the decision snippet and note its source; do not include demos.

Ralph is the default batch entry point; the user may explicitly choose `$implement-spec-subagent-lqy-en` to handle a safely independent frontier. Stop after publishing; prompt the user to choose single-Ticket, Ralph, or subagent implementation, and do not automatically implement or start a loop.

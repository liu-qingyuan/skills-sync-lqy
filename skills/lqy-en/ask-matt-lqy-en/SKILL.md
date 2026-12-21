---
name: ask-matt-lqy-en
description: "Recommend LQY workflows: default Ralph, optional parallel sub-agents, single Ticket, planning, diagnosis, retrospectives and handoff. Recommends only; never starts anything automatically."
disable-model-invocation: true
---

# Choose a Workflow

Before recommending, read the candidate skill's actual `SKILL.md`; do not describe its capabilities from its name alone, and do not run user-only entry points on the user's behalf.

## Main flow

- Idea not yet clear: use `grill-with-docs-lqy-en` when there is a project, otherwise `grill-me-lqy-en`.
- Need a runnable answer: use `prototype-lqy-en` as needed, and bring the validated decisions back into the discussion.
- Multiple Tickets: `to-spec-lqy-en` establishes the parent spec / Git contract, and `to-tickets-lqy-en` publishes implementation Tickets with dependencies.
- Batch implementation: **Ralph is the default entry point**. After the user explicitly starts `ralph-plan-lqy-en`, it consumes ready-for-agent Tickets serially per branch / worktree, handing each to `implement-lqy-en`.
- The user authorizes parallel sub-agent implementation: use `implement-spec-subagent-lqy-en`, reusing the same Spec/Tickets and choosing a shared workspace or separate worktrees by project convention and risk; a single integrator verifies the delivery on a stable snapshot. It is not started automatically after planning.
- Single Ticket: `implement-lqy-en` - TDD at a public Seam, verification, bounded two-axis review, restricted clean, and completion status.
- Writing a PR body: `pr-lqy-en`; it does not require switching from direct commit/push to PRs.
- Session retrospective: the user actively chooses `retro-lqy-en`; standalone it only makes suggestions, and when called by an authorized chief it follows the chief's last-step substitution rule.

Ralph remains the default implementation entry point; when chief is explicitly chosen, follow its delegation and procedure calls, and do not treat installing chief or software-factory vocabulary as having started execution.

## Other entry points

- Need ongoing delegated work with cross-session history: explicitly use `chief-of-staff-lqy-en`, which coordinates fresh-context subagents through its procedures, calls retrospectives and maintains the wiki at the agreed location.
- Designing a software factory: `software-factory-lqy-en`, which organizes the design with task, run and service slots and reads service research material as needed; it is a design language, not an execution engine.
- An observed failure: `diagnosing-bugs-lqy-en`, which first establishes a feedback loop.
- External issue requests: `triage-lqy-en`; work already prepared by a Ticket publisher is not re-triaged, and PRs are not a request entry point.
- Direction still unclear after several sessions: `wayfinder-lqy-en`; decision Tickets do not go into Ralph, and once the route is clear, move on to `to-spec-lqy-en`.
- Real architectural friction right now: `improve-codebase-architecture-lqy-en`, investigating only the relevant hotspots.
- Teaching: `teach-lqy-en`. Editing agent docs: `writing-for-agents-lqy-en`.
- Old personal skills can still be invoked explicitly, but they and their data are not deleted or moved automatically just because upstream removed them.

## Context boundaries

Decide in order: whether continuing the current conversation is enough; whether the next phase can restart from first-hand material such as the Ticket alone; whether a portable handoff across harnesses / directories is needed; whether there is an independent question suited to limited read-only delegation; only then consider compacting.

`handoff-out-lqy-en` outputs a copyable prompt and `handoff-lqy-en` writes a temporary handoff file; neither replaces the other. Do not copy a fixed Token threshold from any particular model; judge by the actual context and complete evidence.

When tracker / domain config is missing, prompt the user to explicitly invoke `setup-matt-pocock-skills-lqy-en`. This workflow stays GitHub Issues-only, with a single domain glossary and English output.

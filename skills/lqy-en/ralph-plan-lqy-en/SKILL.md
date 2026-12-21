---
name: ralph-plan-lqy-en
disable-model-invocation: true
description: "Plan or start an Open Ralph GitHub issue backlog: the worker and launch command follow the project's `docs/agents/agent-runtime.md` (Codex, Pi or Claude Code). Use for `$ralph-plan`, `$ralph`, AFK coding loops, or clearing GitHub issue backlogs."
---

# Ralph Plan

Use only when the user explicitly invokes it or asks to start the loop; "use Ralph as the standard" or updating skills is not authorization to start. The worker, launch command and nesting guard follow the `## Ralph worker` section of the project's `docs/agents/agent-runtime.md`. This skill only owns the launch policy; each iteration's ticket selection, gate, implementation handoff and completion conditions follow `templates/issue-backlog-prompt.md`.

## Boundaries

- A direct invocation starts the loop, unless the user explicitly asks to only plan or not run it.
- When the nesting guard variable declared by the runtime file is set, the current process is already a Ralph iteration; do not start another.
- Only run in the Git worktree of the current session.
- Use the worker declared by the runtime file; switch only when the user explicitly names another worker, and do not modify the runtime file.

## Execution

1. Read `docs/agents/agent-runtime.md`. If it is missing, stop and tell the user to explicitly run `$setup-matt-pocock-skills-lqy-en`; do not guess the worker or command.
2. Launch per its `## Ralph worker` section, taking `<skills-root>` from the value declared in that file; only append non-default parameters the user asked for.
3. Whatever status the launch returns, report the result and log directly; do not automatically retry or switch workers.

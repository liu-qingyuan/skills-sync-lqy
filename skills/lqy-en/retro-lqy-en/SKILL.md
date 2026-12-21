---
name: retro-lqy-en
description: "Session retrospective: suggest navigation, check, rule and tooling improvements from real Pi / Codex sessions. Standalone invocation only makes suggestions; it can also be called by an authorized chief."
disable-model-invocation: true
---

# Session Retrospective

Run when the user explicitly asks for a retrospective, or when `chief-of-staff-lqy-en`, after being explicitly run, calls it as its retrospective procedure. By default, review the current session; when another session is named, read only that session's records, and only if they are accessible. Pi / Codex log paths follow the current environment; do not assume the Claude session format, and do not scan unrelated projects.

First read and follow the `SKILL.md` of `writing-for-agents-lqy-en`. Support conclusions with first-hand session records and the repo's existing conventions; if logs are not accessible, state the limitation and do not fabricate session facts.

## What to look for

- **Navigation**: repeatedly hunting for the same fact, hidden dependencies, docs that can't be found. Prefer improving existing navigation pointers.
- **Checks**: first look at existing check / lint / test and CI. For repeated errors with evidence, prefer eliminating them structurally; if an existing check catches them, reuse it, and if it isn't wired in, suggest wiring it in. When a new check is genuinely needed, give one real counterexample and the verification entry point it would hook into, and state how the check should fail before the fix and pass after it. If it hasn't been re-run, mark it "unverified"; leave questions that need judgment to review.
- **Rules**: whether instructions are duplicated, stale, too heavily always-on, or force the implementing agent to do work that belongs to review.
- **Tooling cost**: repeated queries, oversized output, failed retries, agents / harnesses added for shallow tasks.
- **Information**: run signals or access conditions that are genuinely missing; suggest only the scope required, and do not expand credential, database or production access by default.

## Output and boundaries

When run standalone, sort by impact, and for each item write: session evidence, actual cost, the minimal suggestion, trade-offs, and whether a human decision is needed. Without reliable evidence, do not list something as a confirmed problem.

When run standalone, the retrospective only makes suggestions. Without the user's choice, do not change code, config, AGENTS.md, CI, installed copies or business data, do not install tools, and do not start Ralph, subagent dispatch or scheduled tasks. Do not turn every piece of development into an environment overhaul.

When called by an authorized `chief-of-staff-lqy-en`, run the last step according to that skill's substitution rule: the chief itself selects the candidates worth pursuing and follows up, without applying the standalone per-item selection requirement; the rest of the retrospective process is unchanged.

Hide credentials only in the displayed copy; keep raw logs, config, fixtures and real reproduction inputs intact. If the hidden version is not enough to explain the problem, tell the user about the limitation.

When run standalone, Ralph remains the batch-implementation entry point: improvements the user has approved and made explicit can be implemented separately through the single-Ticket workflow; the retrospective itself does not publish guesses directly as ready-for-agent, nor does it consume these suggestions automatically.

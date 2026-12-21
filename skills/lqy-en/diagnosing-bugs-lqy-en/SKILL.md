---
name: diagnosing-bugs-lqy-en
description: "Diagnose observed bugs, performance regressions, or missed performance targets: build a feedback loop that captures the symptom, minimize the reproduction, test hypotheses, and add a regression test. When showing credentials, keep the raw data and real reproduction inputs intact."
---

# Diagnosing bugs

Build a feedback loop against the actual failure; do not declare a fix from reading code. Skip a phase only when there is a clear reason.

Read the project's designated domain glossary and relevant ADRs; new projects default to `GLOSSARY.md`, and older projects keep using the same glossary they have configured.

## Display boundary

**Hide confirmed credential values only in display copies or reply excerpts**, shown as `<REDACTED>`; fields, structure, types, errors, and correlation information stay as complete as diagnosis needs. Ordinary business IDs, paths, and URLs are not removed just because they look sensitive.

Redaction does not modify `.env`, raw logs, HAR files, business data, databases, fixtures, or local reproduction inputs, and `<REDACTED>` is never written back to the originals or sent to a real API. Reproduction still uses the real credentials; existing environment variables may be used in debugging commands, so the values don't get written into new scripts or replies. Do not migrate application config, and do not add security dependencies, authentication mechanisms, hooks, or check processes.

If hiding something would lose a necessary diagnostic signal, first explain the conflict and the information needed to the user; do not delete fields, change data, or substitute made-up values on your own. If you need to modify permissions or config beyond the original task, explain and confirm first. Keep captured originals for local reproduction; display excerpts do not replace the original evidence.

## 1. Build a feedback loop

First find one command that captures the user's exact symptom. Choose a sufficient method roughly in this order; you don't need to try them all:

1. A failing test at a public seam: unit, integration, or E2E.
2. An HTTP / curl request against the dev server.
3. A CLI invocation with fixed input, compared against known-good output.
4. A browser script that verifies the symptom in the DOM, console, or network.
5. A local replay of a real trace, request, or event.
6. A small-enough temporary test environment that exercises the actual failing path.
7. A property / fuzz loop with fixed random conditions.
8. `git bisect run` between known good and bad versions.
9. A diff of the same input through old / new versions or configs.
10. When a human must click, use the [human-in-the-loop template](scripts/hitl-loop.template.sh); capture only observations, and the user handles sign-in.

Make the loop as fast, deterministic, and clear-signalled as possible; for non-deterministic failures, raise the reproduction rate first rather than pretending one success means it's fixed.

**Done when**: the command has actually been run, and the failure comes from the user's symptom rather than the environment, a fixture, or a typo; state the command, signal, and result, and follow the display boundary above. If you cannot build a loop, list what you tried and ask for the missing conditions; do not keep guessing, and do not touch production on your own.

## 2. Reproduce and minimize

Confirm it is the same failure, save the exact symptom, and check how repeated runs behave.

In an isolated reproduction copy, remove one input, caller, config, or step at a time, rerunning each time; keep only the smallest scenario that still captures the original failure. Minimizing is not permission to delete real business data or overwrite original evidence. If the copy can't preserve the failure, go back to the original local scenario.

## 3. Hypotheses

Before testing, propose 3–5 falsifiable hypotheses ranked by evidence, each stating a prediction: "If X is the cause, changing Y will make the symptom disappear / get worse." Show them to the user; when unattended, you may continue in the order the current evidence suggests, but you may not make permission, data, or requirement decisions on the user's behalf.

## 4. Targeted observation

Each probe maps to one prediction and changes one variable at a time. Prefer a debugger / REPL; otherwise add the necessary logs at the seam that distinguishes hypotheses. Do not log everything.

Temporary logs use a unique `[DEBUG-...]` prefix, and when done you clean up only what you added this time. For performance problems, establish a measurement baseline and profile first; do not substitute more logs for measurement. Once located, choose optimizations per [PERFORMANCE.md](PERFORMANCE.md).

## 5. Fix and regression test

When there is a public Seam that covers the real call pattern, write the regression test before the fix. When a single-caller test cannot cover a failure that spans a call chain, do not claim the regression is locked down; record the missing Seam and don't expand into an architecture overhaul on the side.

1. Turn the minimal reproduction into a failing test and confirm why it fails.
2. If RED was forced through a temporary mutation, diff against an unmodified copy to prove the mutation actually landed; this is not a requirement to manufacture extra failures, and it does not modify production data.
3. Implement the minimal fix that satisfies the original contract, and run the test to confirm GREEN.
4. Rerun the original, unminimized scenario and confirm the actual failure is gone.

## 6. Clean up and finish

- The original symptom is verified gone and the regression test passes, or the inadequate test surface is explicitly recorded.
- Remove this session's `[DEBUG-...]` instrumentation; delete temporary reproduction copies or move them to an explicit debugging location, without deleting original evidence.
- Record the hypothesis that held, the verification commands, and limitations in the completion summary.
- When a larger change is needed, only record a follow-up and let the user choose a retro or architecture investigation; do not automatically load and carry out environment remediation.

Commit, review, close, and stop rules for a single Ralph Ticket still follow `implement-lqy-en` and the tracker contract.

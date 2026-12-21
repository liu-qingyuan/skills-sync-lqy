---
name: handoff-out-lqy-en
description: Generate a compact copy-paste handoff prompt for another AI or fresh session. Use when the user invokes $handoff-out-lqy-en or asks to hand off, delegate, transfer context, or prepare a prompt for another agent. Do not write files and do not execute the handed-off task.
---

# Handoff

Generate a minimal prompt that can be copied to another AI / fresh session. Output it only in chat; don't save files, write to `/tmp`, modify the workspace, or execute the handed-off task.

## Default output

Output only one fenced Markdown code block, addressed directly to the receiving AI.

## Prompt rules

Write only enough information to take over; don't write a plan, PRD, checklist or implementation script. Include by default:

- Objective: the result the user explicitly asked for; don't expand the user's intent on their behalf.
- References: necessary paths, artifacts, URLs, commits or facts from the current session; don't paste long content.
- Boundaries: known scope, non-goals and uncertainties; when unsure, write "not specified".
- Acceptance: the evidence or kinds of verification needed; don't write long command recipes.
- Stop rule: if the work needs to go beyond the objective/boundaries, confirm with the user or report the risk first.

## Default behaviour

- A plain `$handoff-out-lqy-en` asks no follow-up questions; turn uncertainty into confirmation/stop boundaries for the receiving AI.
- Implementation details are left to the receiving AI's judgement by default.
- Public APIs, persistence formats, new dependencies, destructive commands, weakening privacy/security, and unrelated changes require confirmation first by default.
- Match the user's language; keep code identifiers, paths, commands, JSON fields and skill names as they are.

## Maintenance verification

After changes, run at least `quick_validate.py`. Without a real `$handoff-out-lqy-en ...` smoke test, don't claim runtime behaviour is verified.

---
name: sub-cc-cage
description: Delegate tasks to Claude Code in English through `cc-cage`. Use only when the user explicitly asks to use Claude, Claude Code, CC or cage Claude for something.
---

# Delegating to Claude Code (cc-cage)

Run everything through `cc-cage` in bash. Never run `claude` directly and never
start Claude Code with `hc run`.

## Language

**Always communicate with Claude in English.** Write every initial prompt and
follow-up in English, including context, constraints, questions and feedback.
Translate the user's request rather than forwarding it verbatim. Keep code,
paths, error messages and any text that must match exactly in their original form.

Ask Claude to reply in English. Preserve the requested language of deliverables
and report back to the user in their preferred language.

## Short task (a few minutes)

    cc-cage run --cwd <project folder> "<self-contained task in English>"

It waits and prints the result. If it says STILL RUNNING, run the
`cc-cage wait <job name>` it suggests.

## Long task

Do not block and do not use `nohup` or `&`:

    cc-cage run --bg --name <job name> --cwd <project folder> "<self-contained task in English>"

Tell the user it is running, then end your turn. When the automatic `[cc-cage]`
completion notification arrives, run `cc-cage result <job name>` and report to
the user.

## Follow-up in the same Claude session

    cc-cage continue <job name> "<follow-up in English>"      (add --bg for long work)

## Results

- `DONE`: report the result.
- `DONE WITH DENIED ACTIONS` or `ERROR`: tell the user what was refused or
  failed; do not retry on your own.

Progress while it runs: `cc-cage log <job name>`. All commands: `cc-cage --help`.
Job name already taken: pick a new name, or if the user no longer needs the old job, `cc-cage rm <job name>` frees it (`cc-cage stop` alone keeps the record).

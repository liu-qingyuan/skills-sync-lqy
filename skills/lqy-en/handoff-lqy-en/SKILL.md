---
name: handoff-lqy-en
disable-model-invocation: true
description: Compact the current conversation into a handoff document for another agent to pick up.
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save it to the temporary directory of the user's OS - not the current workspace.

Include a "Suggested skills" section in the document, suggesting which skills the agent should invoke.

Do not duplicate content already captured in other artifacts (PRDs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Hide confirmed real credential values only in the presented copy of the new handoff document; don't modify source logs, configuration, fixtures, business data or real reproduction inputs. Keep the necessary structure and diagnostic identifiers; if hiding something would block continuing the work, state the limitation and ask the user, rather than sanitising the originals on your own.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the document accordingly.

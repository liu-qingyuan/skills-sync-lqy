---
name: simple-lqy-en
description: Simplify code, docs, prompts, configuration, diagrams, plans, specs and workflows while preserving intent, necessary behaviour and contracts. Use when the user asks to simplify, trim, deduplicate, reduce complexity or improve readability, or mentions over-design, over-engineering, YAGNI or minimal implementation.
---

# simple

## The minimal-solution ladder

First understand the task, the existing implementation and the real scope of impact, then check from the top down; stop at the first level that fully meets the requirement:

1. Does this need to exist? If not, don't add it.
2. Can you reuse an existing project implementation, the standard library, platform capabilities or an installed dependency?
3. Only as a last resort, write the smallest new content that meets the requirement.

The smallest change must land in the right place. A small patch in the wrong place only creates the next change.

## Simplification rules

- Preserve observable behaviour, user intent, public contracts, necessary data and security constraints, unless the user explicitly authorises changing them.
- Distinguish essential complexity from accidental complexity first, and delete only the latter.
- Prefer reducing concepts, branches, headings, nodes, options and special cases.
- Use direct, task-oriented wording; avoid vagueness, showing off, and compressed phrasing that needs extra explanation.
- Where it helps reading, keep each paragraph, node or function focused on one idea, but don't chop things into many tiny fragments.
- Don't trade fewer lines for deeper nesting, higher information density or worse debuggability.

## By artifact

- Code: trace the real call chain and put the fix at the root cause or shared path; delete dead code, duplicate paths, pointless wrappers, over-abstracted helpers, deep nesting and speculative extension points; verify behaviour with existing tests or a focused smoke check.
- Markdown/docs: lead with the conclusion, delete duplicated content, merge synonymous headings, and keep only the context the audience needs; when an example is clearer, use it instead of a long explanation.
- Flowcharts/Mermaid: emphasise the main path, merge trivial nodes and delete decorative styling; split a diagram only when a single one is hard to read, and validate the syntax where possible.
- Prompts/skills/plans: condense long-winded steps into the goal, default behaviour, output contract, boundaries and stop conditions.
- Configuration/workflows: delete unused options and duplicate sources of truth; remove manual steps when an existing command or convention can safely replace them.

Read the [maintenance principles](references/maintenance.md) only when maintaining this skill.

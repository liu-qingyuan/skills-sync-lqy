---
name: clean
description: "Remove accidental complexity from code, docs, skills, configuration, UI and workflows within an explicit scope, while preserving observable behaviour and public contracts. Use for clean, cleanup, refactor or deslop; read $simple to choose the smallest complete change, and also read $codebase-design-lqy-en or $codebase-design-lqy when a Module, Interface or Seam is involved."
---

# clean

Remove accidental complexity within an explicit file scope. When the user explicitly authorises a behaviour change, the new contract both sides confirmed governs; otherwise observable behaviour, public contracts, necessary data and security constraints must be the same before and after the cleanup.

## Contract

- When the caller gives a file list, stay strictly within that list; otherwise determine the smallest scope from the request and the real call chain, and state it before editing.
- Don't handle out-of-scope problems. If the cleanup would have to change behaviour, a public contract, dependencies or out-of-scope files, stop and confirm with the user.
- Don't add dependencies, configuration, Interfaces, Adapters or extension points unless the current requirement proves them necessary.

## Basis for judgement

- Before starting, read and follow `$simple`, and choose the first complete solution in the order "delete, reuse, smallest addition".
- Read and follow `$codebase-design-lqy-en` (or `$codebase-design-lqy`, whichever is installed) only when a candidate change involves a Module, Interface, Implementation, Seam, Adapter, Depth or Information Leakage.
- Handle only problems backed by evidence from the current code, call chain, tests or diff; the principles of the two skills cannot replace that evidence.

## Process

1. **Lock down behaviour**
   - Inspect the target files, the real call chain, the existing diff and project conventions; list the behaviour that must not change and the problems you intend to remove.
   - Run targeted regression tests before editing; where behaviour lacks protection, add the smallest tests needed. For docs, skills and configuration, use the corresponding validator or smoke check.

2. **Draw up a minimal cleanup plan**
   - Focus on dead code, duplication of the same knowledge, pointless indirection, swallowed errors, silent defaults, untested alternative paths and Information Leakage.
   - Fallbacks that hide errors, bypass contracts or lack tests should be deleted or turned into explicit failures.
   - A fallback may stay only if it sits on a real external, version-compatibility or fail-safe seam, keeps the failure evidence, and both the main path and the fallback path are tested.

3. **Execute one category at a time**
   - Handle only one kind of problem per round, preferring to fix the root cause or shared path; don't add a duplicate "clean" path next to the old one.
   - Run the most relevant verification at the end of each round. When new evidence shows the plan doesn't hold, update the plan; when scope or behaviour would change, stop and ask.

4. **Verify and report**
   - Run the project's existing relevant tests, lint, typecheck, build, contract tests and static or security checks, and run `git diff --check`.
   - Confirm the diff is minimal, the scope is correct and no debugging leftovers remain; for any check that cannot be run, state why and give alternative evidence.
   - Briefly report the scope, whether anything changed, the simplifications made, the behaviour evidence, check results, fallback or design decisions, and remaining risks.

---
name: tdd-lqy-en
description: Test-driven development and test strategy. Use for test-first features or bugs, red-green-refactor, or when deciding test levels, mock boundaries, and contract coverage.
---

# Test-driven development

## Contract

- Verify observable behavior through the public Interface; the Implementation may be rewritten, and tests should not change because of it.
- The feature proves that an abstraction needs to exist. Before the first RED, settle on the smallest complete Interface that satisfies the current requirement; every cycle adds behavior through that Interface. Do not let a single test sprout a one-off public method, mode, or special branch.
- Pick the lowest sufficient test level by risk; when the level, mock, or contract boundary is unclear, read [TEST-STRATEGY.md](TEST-STRATEGY.md).
- Read the project's designated domain glossary (`GLOSSARY.md` by default for new projects) and relevant ADRs; prefer determining the contract from the spec, existing code, and tests, and only ask the user about real ambiguity.
- When a Module, Interface, Seam, or knowledge ownership needs to change, use `$codebase-design-lqy-en` before the first RED.

See [tests.md](tests.md) for test examples and [mocking.md](mocking.md) for mock constraints.

## Cycle

### 1. Pick the behavior

Confirm the current test command, public Interface, and highest-priority behavior. Reuse Seams the spec has already confirmed; when proposing a new Seam, state in one line what it can catch and what it will miss, and only ask for confirmation on real ambiguity. For a bug fix, first reproduce the observed regression through the public surface. Do not write all the tests up front.

### 2. RED

Write exactly one test, and confirm it fails because the target behavior is missing, not because of the environment, a fixture, or a typo.

### 3. GREEN

Write the minimal implementation that satisfies the current contract and run the focused test. Minimal implementation does not mean a one-off patch; do not add future features, speculative abstractions, or production entry points that serve only the current test.

### 4. REFACTOR

Refactor only when green. When new code shows concrete design evidence, use the design review from `$codebase-design-lqy-en` as needed; make one minimal structural change at a time and rerun the tests immediately. Do not mechanically split out helpers, classes, or value objects based on code length, the appearance of duplication, or test convenience.

### 5. Repeat

Repeat RED → GREEN → REFACTOR for the next most important behavior until the current acceptance is complete.

## No defensive code

Write only the code the current behavior needs. Defensive code is a side effect: it adds maintenance surface, masks real errors, and leaves the project stuck at "technically done, but the real site never ran".

- Do not add error handling, fallbacks, guards, or validation for scenarios that cannot happen; trust internal code and framework guarantees, and validate only at system boundaries (user input, external APIs).
- Do not swallow errors with broad `try/except` / `catch` or silent defaults; let errors throw directly or surface explicitly.
- Do not add "unverified / unknown" style states, tokens, or version checks unless user-visible behavior requires them.
- Do not build helpers or abstractions for one-time operations. Complexity is capped at the minimum the current task needs.

## Anti-pattern

Do not write tests in bulk and then implement in bulk. This horizontal slice commits early to imagined behavior and test structure. Use a tracer bullet / vertical slice: one behavior, one RED/GREEN cycle, one round of feedback.

## Stop conditions

- Tests protect the current behavior or contract through the public Interface.
- The test level is enough to catch the current risk, without expanding to every edge case.
- Production code has no test-only entry points, speculative features, or defensive code serving only hypothetical scenarios.
- The focused tests and the relevant full test suite have been run, or the reason they could not be run is stated explicitly.

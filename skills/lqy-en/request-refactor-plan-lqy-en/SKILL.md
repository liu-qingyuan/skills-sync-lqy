---
name: request-refactor-plan-lqy-en
disable-model-invocation: true
description: Create a detailed refactor plan of tiny commits through a user interview, then file it as a GitHub issue. Use when the user wants to plan a refactor, create a refactoring RFC or break a refactor into safe incremental steps.
---

This skill is invoked when the user wants to create a refactor request. Go through the steps below. You may skip steps if you don't consider them necessary.

1. Ask the user for a detailed description of the problem they want to solve and any potential solutions they already have in mind.

2. Explore the repo to verify their assertions and understand the current state of the codebase.

3. Ask the user whether they have considered other options, and proactively present alternatives.

4. Interview the user about the implementation. Be extremely detailed and thorough.

5. Pin down the exact scope of the implementation. Work out what you plan to change and what you plan not to change.

6. Look in the codebase to check test coverage of this area. If test coverage is insufficient, ask the user what their testing plan is.

7. Break the implementation into a plan of tiny commits. Remember Martin Fowler's advice: "make each refactoring step as small as possible, so that you can always see the program working."

8. Create a GitHub issue with the refactor plan. Use the following template for the issue description:

<refactor-plan-template>

## Problem Statement

The problem the developer is facing, from the developer's perspective.

## Solution

The solution to the problem, from the developer's perspective.

## Commits

A long, detailed implementation plan. Write the plan in plain English, breaking the implementation down into the tiniest commits possible. Each commit should leave the codebase in a working state.

## Decision Document

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do not include specific file paths or code snippets. They may become outdated very quickly.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this refactor.

## Further Notes (optional)

Any further notes about the refactor.

</refactor-plan-template>

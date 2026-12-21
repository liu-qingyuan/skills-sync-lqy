---
name: mermaid-gate-lqy-en
description: "Decide whether a task needs Mermaid design diagrams, and define the 8 diagrams required when it does: architecture/call-relationship, sequence, state, and class diagrams, each in a current and a target version."
---

# Mermaid Design Diagram Gate

`$to-spec-lqy-en` references it when writing a spec to record the parent decision; `$to-tickets-lqy-en` references it when planning Tickets to record each Ticket's local decision; `$implement-lqy-en` uses it before starting implementation to check whether the current Ticket already satisfies it.

## Gate

First decide whether the current Ticket needs Mermaid diagrams.

- **Diagrams needed**: the change alters architecture boundaries, public interfaces, adapter contracts, state machines, main call flows, or cross-module dependencies.
- **No diagrams needed**: pure documentation, research notes, copy, or small fixes with no interface change.

This is a gate; not every task is forced to draw diagrams. When diagrams are needed, the 8 diagrams must be produced first; when they are not, the reason must be stated in the Ticket, an issue comment, or the PR description.

## The 8 required diagrams

When diagrams are needed, first use `/mermaid-visualizer-lqy-en` and put the diagrams in the issue body, an issue comment, or the PR description, then start implementing.

Draw 4 kinds of diagrams, each with a **current** and a **target** version, 8 in total:

- **Architecture/call-relationship diagram**: module boundaries, interfaces, adapters, cross-module dependencies, and call direction.
- **Sequence diagram**: the step order of one request, one tool call, or one business flow.
- **State diagram**: state machine, lifecycle, task states, or a flow that can roll back.
- **Class diagram**: the local class/interface structure, responsibilities, and dependencies involved in the current Ticket; avoid drawing a whole-project class diagram.

If the corresponding structure doesn't exist yet, still draw the "current" diagram and clearly mark that the structure does not currently exist.

## Writing Ticket acceptance criteria

When diagrams are needed, the Ticket's acceptance criteria state only the deliverable; do not repeat the gate's decision conditions. Recommended wording:

- [ ] Provide the 8 Mermaid diagrams: architecture/call-relationship, sequence, state, and class diagrams, each in current and target versions, with an explanation of the change's impact.

Do not write decision conditions such as "if it touches architecture boundaries, public interfaces, adapter contracts, state machines, main call flows, or cross-module dependencies" into the TODO; those decisions belong only to this gate.

## Update rule

If, during implementation, interfaces, state machines, dependency direction, or call flows diverge from the diagrams, update the diagrams first, then continue implementing. Before finishing, confirm the retained diagrams reflect the final implementation.

## How to invoke

Callers only need to reference `$mermaid-gate-lqy-en`; do not repeat this skill's details in generic Ticket templates. The AI should use this skill to decide whether the current Ticket needs diagrams and, when it does, provide the 8 diagrams; when it doesn't, state the reason.

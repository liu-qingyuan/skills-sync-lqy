---
name: improve-codebase-architecture-lqy-en
description: "Investigate deep-module deepening opportunities around real change hotspots, present candidates as HTML, then let the user choose whether to continue designing."
disable-model-invocation: true
---

# Improve Codebase Architecture

Investigate only real architectural friction; don't implement refactors automatically. First read the `SKILL.md` of `codebase-design-lqy-en` and use its shared vocabulary: Module, Interface, Depth, Seam, Adapter, Leverage, Locality; domain names come from the project's designated glossary (`GLOSSARY.md` by default for new projects).

## Explore

When the user names a direction, investigate only that module, subsystem or pain point; otherwise identify continually edited hotspots from recent Git changes, and widen the search only if there is no obvious hotspot. Don't invent refactoring tasks for corners that never change.

Read the relevant ADRs and respect existing trade-offs. When read-only agent capability exists and the investigation is independent, you may delegate it, using a fresh context that does not inherit the current conversation; otherwise investigate directly. Don't assume a Claude Explore agent, and don't set up a new execution platform.

Judge by actual friction: does understanding one concept mean bouncing between several shallow modules; do callers hold internal policy; is the same knowledge scattered; does a real failure lack a public test surface? Use the deletion test to judge whether complexity would vanish or move back to callers; don't propose refactors based on line counts or file counts.

## Present candidates

Following [HTML-REPORT.md](HTML-REPORT.md), write a self-contained HTML file to the OS temp directory, give its absolute path, and open it when the environment supports that. For each candidate show only: related files, the concrete friction, the smallest change, the Locality / Leverage / testing gain, current / target diagrams and recommendation strength. Use the clearest diagram; don't generate every kind of diagram just for show.

When a candidate conflicts with an ADR, raise it only when there is real evidence supporting a revisit, and label it clearly. Don't design a full Interface up front for candidates that have not been chosen. After the report, ask the user which one they want to pursue.

## After the user chooses

Read and follow the `SKILL.md` of `grilling-lqy-en` to clarify constraints, dependencies, the Seam and which tests to keep. Read and follow `domain-modeling-lqy-en` only when actively clarifying terms; ordinary reading of the vocabulary does not start modelling.

Write confirmed concepts into the project's same designated glossary; don't automatically migrate old documents or write to two places. Suggest an ADR only for trade-offs that are real and hard to reverse. Use codebase-design's Design It Twice only when the user explicitly wants to compare several Interfaces; without parallel capability, compare serially, and don't turn a design investigation into a multi-agent implementation.

The user chooses the next step: form a spec, a single Ticket, or keep the investigation as is. Don't start Ralph automatically, and don't directly remediate the project environment.

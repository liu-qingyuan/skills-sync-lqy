---
name: writing-for-agents-lqy-en
description: "Write documents that agents read: skills, AGENTS.md, and instructions loaded by reference. Use when creating or editing these files, tightening triggers, completion criteria, and on-demand loading."
---

# Writing for agents

Get agents to follow the same process reliably, rather than forcing the same output every time. Applies to skills, always-loaded instructions, and documents loaded by reference; read [SKILL-MECHANICS.md](SKILL-MECHANICS.md) when writing a skill.

## Context pointer

A **context pointer** is a reference in always-loaded context: it says what the external material is and when to read it. A skill description and a document pointer in AGENTS.md are the same kind of object.

Improve the trigger wording before considering loading the body permanently: put the concept word first, one trigger per real branch, and don't repeat the same branch with several synonyms. A pointer pays a token cost every turn, so trim it more strictly than the body.

## Two costs

- **Context load**: always-loaded instructions and descriptions occupy context and attention every turn.
- **Cognitive load**: the human has to remember which documents exist and when to use them. Keep entry points that need human judgment; remove memory burden the human doesn't need.

Load bodies on demand through pointers instead of compressing all reference material into always-loaded files.

## Information hierarchy and organization

Content splits into ordered **steps** and on-demand **reference**; a document is not required to have both.

1. Body steps: what to do now.
2. Body reference: rules every branch needs.
3. External reference: details only some branches need, placed in a supporting file in the same directory with an explicit pointer.

**Progressive disclosure**: inline what everyone needs, push branch-specific content down. Pushing too much down hides required rules; keeping too much buries the steps.

**Co-location**: keep a concept's definition, rules, and exceptions together rather than scattering them across headings. **Sprawl** is a document that is too long even though every sentence is useful; divide it by branch or sequence, rather than slicing it into many shallow wrappers.

## Completion criteria

Each step's completion condition should be observable and cover the necessary behavior. Tighten vague conditions first, so later steps don't tempt the agent into declaring completion early; only a real context boundary can move later content out of view, and an inline invocation cannot clear context.

Splitting by step is only worth it when completion conditions are vague and premature completion has actually been observed. Not every phase needs a new skill, handoff, or subagent.

## Leading word

Use compact concept words the model already understands and the project uses repeatedly, such as seam, tracer bullet, frontier. Once defined, repeat the word, not the whole meaning; don't invent new terms to sound professional.

Prefer describing the target behavior. Use prohibitions only for real boundaries that can't be expressed positively, and pair them with what to do instead; don't substitute an endless list of prohibitions for a clear contract.

## Cutting

- **Single source of truth**: one meaning lives in one authoritative place; reference it, don't copy it.
- **Cache**: config, directories, package.json, and `--help` are already sources of truth. Don't copy facts a simple query can return; documents hold conventions, rationale, and gotchas that can't be looked up. When an expensive query really must be cached, state the source.
- **Relevance**: remove accumulated layers that are irrelevant to the task or outdated; don't keep adding instructions because "keeping it is safe".
- **No-op**: delete sentences that don't change agent behavior. Whether something is a no-op depends on the current model and real run evidence, not on argument.

Preserve existing public contracts, project data, and necessary boundaries. Trimming documents is not authorization to change project structure, delete old personal skills, or add new safety processes.

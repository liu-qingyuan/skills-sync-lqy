---
name: domain-modeling-lqy-en
description: "Actively sharpen domain terms and models, and maintain the project's GLOSSARY.md or related ADRs. Use when discussing concepts, clarifying business boundaries, or changing domain docs; merely reading the glossary does not need this workflow."
---

# Domain modeling

Actively challenge terms, clarify the model with concrete scenarios, and write conclusions down as soon as they are clear. Merely reading domain vocabulary is ordinary exploration and does not require active modeling.

## One authoritative glossary

Follow the path designated by the project's `docs/agents/domain.md` or AGENTS.md first. New projects default to a root `GLOSSARY.md`; multi-domain projects find the relevant domain through `GLOSSARY-MAP.md`.

If an unmigrated project designates `CONTEXT.md` / `CONTEXT-MAP.md`, keep reading and writing that same configured document; if nothing is configured but only a legacy CONTEXT exists, keep using it as well. Do not rename automatically or create a second glossary; migration requires an explicit choice by the user. If both files exist and there is no authoritative path, ask first; do not guess and merge.

Create the glossary and ADRs only when there is real content. See [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md) for the glossary format and [ADR-FORMAT.md](ADR-FORMAT.md) for the decision format.

```text
/
├── GLOSSARY.md
└── docs/adr/           # created lazily
```

The glossary holds only domain concepts, not implementation details, specs, or scratch notes. ADRs hold real trade-offs and do not repeat term definitions.

## Session discipline

- When the user's wording conflicts with a defined term, point it out immediately, separate the different concepts, and propose a precise canonical name.
- Test rules with concrete edge scenarios, confirming domain relationships rather than inventing how the system ought to behave.
- Before asking, read the code, tests, config, glossary, and ADRs; an available and up-to-date GitNexus only helps you locate things, and key facts are verified against source / tests. Do not ask the user about facts you can look up.
- When the user describes the current system, state the behavior you have found; when they describe a future goal, point out how it differs from the current state and let the user decide whether to change the business rules.
- Once a term is clear, update the same authoritative document promptly; do not change code or clean data on the side just because a name was discussed.

## ADR

Propose an ADR only when all of these hold: hard to reverse, a future reader would wonder why, and a real trade-off between alternatives. Otherwise, don't write one. Conflicts with existing ADRs must be called out, not silently overridden.

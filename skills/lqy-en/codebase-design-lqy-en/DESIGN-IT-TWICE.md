# Design It Twice

When the user wants to explore alternative interfaces for a chosen deepening candidate, use this parallel sub-agent pattern. It is based on Ousterhout's "Design It Twice" idea: your first idea is unlikely to be the best.

Uses the vocabulary in [SKILL.md](SKILL.md): **module**, **interface**, **seam**, **adapter**, **leverage**.

## Process

### 1. Frame the problem space

Before spawning sub-agents, write a user-facing explanation of the problem space for the chosen candidate:

- The constraints any new interface must satisfy
- The dependencies it would rely on, and which category they fall into (see [DEEPENING.md](DEEPENING.md))
- A rough illustrative code sketch to ground the constraints in a concrete scenario: not a proposal, just a way to make the constraints clearer

Show this to the user, then immediately proceed to Step 2. The user can read and think while the sub-agents work in parallel.

### 2. Spawn sub-agents

When the user explicitly chooses parallel design and the current harness supports it, use the actual agent tool to spawn 3 read-only sub-agents at once, each with a fresh context that does not inherit the current conversation; without parallel capability, compare serially in the same context and don't set up a new execution platform. Each sub-agent must produce a **radically different** interface for the deepened module; add a 4th only when there is a real cross-seam dependency.

Give each sub-agent a separate technical brief (file paths, coupling details, dependency category from [DEEPENING.md](DEEPENING.md), what sits behind the seam). This brief is independent of the user-facing problem-space explanation in Step 1. Give each agent a different design constraint:

- Agent 1: "Minimise the contract the caller must learn and coordinate; the method count is only a cost signal, not a goal."
- Agent 2: "Find the most general semantics across the currently known requirements; don't add speculative extension points."
- Agent 3: "Optimise for the most common caller, so the default path expresses only the necessary intent."
- Agent 4 (only when there is a real cross-seam dependency): "Design the port and Adapters, and show that the Seam is real."

Include both the [SKILL.md](SKILL.md) vocabulary and the project's designated glossary (GLOSSARY.md by default for new projects) in the brief, so each sub-agent names things consistently with the project's architecture language and domain language.

Each sub-agent outputs:

1. Interface (types, methods, params, plus preconditions, postconditions, invariants, ordering, error modes)
2. Usage example showing how callers use it
3. What the implementation hides behind the seam
4. Strategy and Adapters for real dependencies (see [DEEPENING.md](DEEPENING.md))
5. Trade-offs: where leverage is high, where it's thin

### 3. Present and compare

Present designs sequentially so the user can absorb each one, then compare them in prose. Compare caller usability and the total contract that must be learned first, then **Depth**, **Locality**, **Information Leakage**, **Seam**, Implementation complexity and required performance.

After comparing, give your own recommendation: which design you think is strongest and why. If elements from different designs would combine well, propose a hybrid. Be opinionated: the user needs a recommendation with judgement, not a menu.

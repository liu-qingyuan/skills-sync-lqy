---
name: codebase-design-lqy-en
description: Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs the deep-module vocabulary.
---

# Codebase Design

Design **deep modules**: hide a lot of behaviour behind a small interface, place that interface at a clean seam, and test the module through that interface. Use this language and these principles whenever code is being designed or restructured. Don't just pile one-off patches on for the current feature, and don't design a complete system up front either; let each real requirement land in a sustainable Module and Interface. The aim is leverage for callers, locality for maintainers, and code that is easy to test. Match the design effort to the risk and complexity of this change; there is no fixed time ratio.

## Glossary

Use these terms exactly: don't substitute "component," "service," "API," or "boundary." Consistent language is the whole point of this vocabulary.

**Module**: anything with an interface and an implementation. Deliberately scale-agnostic: it can be a function, a class, a package, or a tier-spanning slice. _Avoid_: unit, component, service.

**Interface**: everything a caller must know to use the module correctly: not just the type signature, but also invariants, ordering constraints, error modes, required configuration, and performance characteristics. _Avoid_: API, signature (too narrow: they describe only the type-level surface).

**Contract**: the semantics in an Interface that both sides must honour: Preconditions (what the caller must satisfy), Postconditions (what the module guarantees) and Invariants (constraints the externally observable state must satisfy). Errors, side effects, atomicity and required performance are also part of the Contract; it is not limited to type declarations.

**Implementation**: what's inside a module, its body of code. Distinct from **Adapter**: a thing can be a small adapter with a large implementation (such as a Postgres repository) or a large adapter with a small implementation (such as an in-memory fake). Say "adapter" when the seam is the topic; say "implementation" otherwise.

**Depth**: leverage at the interface: how much behaviour a caller (or test) can drive per unit of interface they learn. A module is **deep** when a lot of behaviour sits behind a small interface, and **shallow** when the interface is nearly as complex as the implementation.

**Seam** _(Michael Feathers)_: a place where you can alter behaviour without editing in that place; that is, the *location* at which a module's interface lives. Where to put the seam is a design decision in its own right, separate from what goes behind it. _Avoid_: boundary (easily confused with DDD's bounded context).

**Adapter**: a concrete thing that satisfies an interface at a seam. It describes a *role* (which slot it fills), not substance (what's inside).

**Leverage**: what callers get from depth: more capability per unit of interface they learn. One implementation keeps paying back across N call sites and M tests.

**Locality**: what maintainers get from depth: change, bugs, knowledge and verification concentrate in one place instead of spreading across callers. Fix once, fixed everywhere.

**Orthogonality**: an Implementation change that preserves the Contract should not require other Modules to understand or synchronously change internal details. It does not mean zero dependencies, and it does not promise that a Contract change leaves callers unaffected.

**Information Leakage**: the same design decision or piece of knowledge is owned separately by several Modules. If one change to a format, protocol, invariant or policy has to be understood and made again in several places, that knowledge has leaked; let one Module own it and have other callers depend only on its Interface. A single source of truth does not mean a single file or a single representation; types, tests and generated artifacts may express the same Contract, but they should not each copy the decision-making authority over the rule.

## Diagnosing complexity

Locate symptoms using the real change at hand first. Constraints that can be decided precisely (such as the business layer must not import a given SDK) are best guaranteed by dependency structure or types; otherwise hook them into the project's existing lint, contract tests or CI, and verify with violating and valid samples. When comparing changes, fix the scope and baseline, and report the specific violating dependencies; do not combine line counts, fan-out or adapter counts into an architecture score.

- **Change Amplification**: one rule change has to be repeated in many places; distinguish a necessary contract migration from duplicated ownership of the same knowledge.
- **Cognitive Load**: the caller has to remember too much state, call ordering or internal mechanics to use the Interface correctly.
- **Unknown Unknowns**: impact points hide in shared state, implicit conventions or undeclared dependencies; check the actual call chain and the Contract, state clearly which impacts remain unverified, and don't claim to have been exhaustive.

## Deep vs shallow

- **Deep module**: the caller learns a small, stable Interface and gets a lot of behaviour; the Implementation absorbs complexity and volatility.
- **Shallow module**: the caller must understand or coordinate complexity close to that of the Implementation; the module mostly passes through, or leaks policy choices to the caller.

The criterion is the Interface's Leverage, not the method count or line count as such.

When designing an Interface, first separate the two sides: the caller expresses only its unavoidable intent, and knows the observable result, the scope of side effects, the error modes and the atomicity guarantees; it does not need to know how the module does the work. Validation implementation, branches and ordering, compatibility mechanisms, atomic-commit and error-handling mechanisms, and volatile dependencies belong to the Implementation and should be hidden as far as possible.

Put the Contract into types, schemas, documentation next to the declaration, and public-behaviour tests. For example, a batch save should make explicit which inputs are allowed, what result is visible after success, and whether a failure may commit partially, not just the `save(items)` signature; don't introduce a contract framework by default.

The number of methods and parameters is only a signal of Interface cost, not a goal; an Interface can have several public entry points. Then ask:

- Can I reduce the number of methods?
- Can I simplify the parameters?
- Does it accept only the data its own responsibility needs, and do similar semantics follow consistent naming, return value and error conventions?
- Can I hide more complexity inside?
- Can common calls supply only the necessary input and let the module choose a natural default policy? Use explicit optional parameters only for rare, observable intent the caller must express; prefer keyword-only parameters where the language supports them, and don't turn internal modes or policy combinations into options.
- Merge specialised entry points only when one simple entry point covers several current needs without introducing parameter/mode combinations; keep distinct entry points when lifecycle, permissions, ownership, return value or error contract are independent, and don't decide by the number of internal paths.
- If the caller needs extra glue code, execution orchestration or implementation knowledge to complete a common task, the Interface is over-general; move the complexity back into the Implementation, or keep a separate entry point with clear semantics.

## Principles

- **Minimal runnable first.** The first version gets the confirmed core path running; it does not aim for a complete system. New constraints such as security, authentication or moderation are included only when the user explicitly raises them or confirms them when asked; unconfirmed ones are not added by default. If one is genuinely a necessary condition for the current goal to hold, state the specific evidence in the first relevant discussion; if you only discover it later, go back to the discussion rather than adding it on your own or silently omitting it. Confirmed Contracts must still be met; "get it running first" is no excuse to drop them.
- **Depth is a property of the interface, not the implementation.** A deep module can be internally composed of small, mockable, swappable parts; they just aren't part of the interface. A module can have **internal seams** (private to its implementation, used by its own tests) as well as an **external seam** at its interface.
- **Necessary facts must be exposed.** What the caller must choose, supply or observe to use the module correctly should enter the Interface through clear parameters, methods or contracts. Hide only implementation details the caller does not need to coordinate, and don't expose internal mechanics just for test convenience.
- **Explicit dependencies and state ownership.** By default, don't add mutable global variables or module-level/static shared state, and don't hide dependencies behind singletons and shared caches. State that genuinely must be shared is governed by a clear Module that owns its rules and lifecycle and is accessed through an Interface. Truly immutable constants can stay; don't mechanically add wrappers just to remove the "global" form.
- **Pull Complexity Downward.** Pull down only validation, orchestration and compatibility complexity that the confirmed Contract requires and that belongs to this Module's abstraction, so the Implementation absorbs it and multiple callers don't coordinate it repeatedly; policies the caller must choose are still expressed in the Interface, and rules from other use cases are not swallowed. Pulling existing complexity down is not a licence to add new requirements.
- **Define Errors Out of Existence.** Fold a special case into normal semantics only when callers don't need to distinguish it and the existing Contract allows it; changing observable behaviour requires confirming the new Contract first. Errors the caller needs for its decisions still go into the Interface; don't silently swallow errors or add fallback/retry on your own.
- **Deep modules don't eliminate coupling.** Callers are necessarily coupled to the Interface; parts of the Implementation that change for the same reason may be cohesively coupled. External coupling should land on semantically stable contracts, with volatile providers, frameworks and execution policies kept inside; "commonly used" or "reusable" does not by itself mean stable.
- **Avoid Temporal Decomposition.** Execution order can live in orchestration, but Modules should be divided by shared knowledge, invariants and reasons to change, not by when operations happen. When several stages use the same format, protocol or rule, concentrate that knowledge in one Module; a stage becomes its own Module only when it owns independent knowledge, invariants or reasons to change.
- **Avoid Special-General Mixture.** General versus special is judged only relative to the same mechanism. A Module absorbs only complexity that belongs to its own abstraction; policy for a specific use case stays in the Module that owns that use case. If a change to one use case forces the general mechanism to change, special-purpose knowledge has leaked into the general implementation.
- **Documentation must not replace or pollute a clear Interface.** The observable contract the caller must know is expressed by public names, types and doc comments next to the declaration, and protected by interface tests; those comments don't describe implementation mechanics the caller doesn't need, and internal code comments only explain the Implementation's what/why. ADRs record trade-offs and the project's designated glossary (`GLOSSARY.md` by default for new projects) records domain concepts; neither replaces the public declaration.
- **The Module deletion test.** Imagine deleting the module. If complexity vanishes too, it was only a pass-through layer. If complexity reappears across N callers, it is earning its keep.
- **The interface is the test surface.** Callers and tests cross the same seam. If you want to test past the interface, the module is probably the wrong shape.
- **Judge seams by the knowledge they isolate, not by counting adapters.** A single real vendor may already need its protocol isolated; if callers don't have to understand any less as a result, don't add ports or fakes just to make up the numbers.

## Designing for testability

Good Interfaces make testing natural:

- Inject external dependencies at the composition root or when the module is constructed; don't create them inside behaviour, and don't force every business caller to pass providers/frameworks along.
- Return results where possible; necessary side effects, errors and write scope must become an explicit Interface contract.

## Relationships

- A **Module** has exactly one **Interface** (the surface it presents to callers and tests).
- **Depth** is a property of a **Module**, measured against its **Interface**.
- A **Seam** is where a **Module**'s **Interface** lives.
- An **Adapter** sits at a **Seam** and satisfies the **Interface**.
- **Depth** produces **Leverage** for callers and **Locality** for maintainers.

## Rejected framings

- **Depth as the ratio of Implementation lines to Interface lines**: depth is about the Interface's Leverage, that is, how much behaviour a caller gets per unit of contract learned; LOC is not the metric, and padding the implementation does not add depth.
- **"Interface" as the TypeScript `interface` keyword or a class's public methods**: too narrow: interface here includes every fact a caller must know.
- **"Boundary"**: easily confused with DDD's bounded context. Say **seam** or **interface**.

## Load on demand

- **Reviewing an existing design**: read [DESIGN-REVIEW.md](DESIGN-REVIEW.md) and check only Red Flags that relate to the current change and have concrete evidence.
- **Deepening a cluster of modules given its dependencies**: read [DEEPENING.md](DEEPENING.md): dependency categories, seam discipline, and replace-don't-layer testing.
- **Exploring alternative interfaces**: read [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md): spin up parallel sub-agents to design the interface in several radically different ways, then compare on depth, locality and seam placement.
- **Deciding process, service, package, lazy-load or deployment splits**: read [PACKAGING.md](PACKAGING.md): settle the Modules first, then choose where to split runtime units by communication volume.

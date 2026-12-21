# Design Review

Use this when reviewing an existing design or looking for design problems. A Red Flag is an investigation signal, not a refactoring verdict; check only the items related to the current change, cite concrete evidence, and decide whether to change anything based on the system's total complexity.

## Review discipline

- **Complexity is incremental**: don't ignore a single evidenced dependency or obscurity just because it is small; deal with it when the current task can remove it with a minimal change, otherwise only state its impact. Don't use this as a reason to expand into unrelated cleanup, speculative abstraction or optional hardening.
- **Working code isn't enough / Tactical Patch**: passing tests is necessary; the current feature should also land in a Module, Interface and knowledge ownership that stay clear over the long term, rather than forming a one-off patch. When a use-case-specific branch is added to a general implementation, check whether the policy is in the wrong Module. Fix design problems that real requirements expose; don't predict the future or expand the scope.

## Modules and abstractions

- **Different layers, different abstractions**: if adjacent layers expose and hand on almost the same abstraction, check whether each layer owns an independent contract, knowledge or significant behaviour; if not, delete or merge. Several sibling implementations may satisfy the same Interface; don't rename, add wrappers or add layers just to manufacture a difference.
- **Pass-Through Method**: a method that only forwards arguments to a similar Interface adds Interface complexity and signature dependencies without adding functionality. Check responsibility ownership, and prefer exposing the lower layer directly, redistributing responsibilities or merging Modules; keep a similar Interface only when the layer contributes significant, independent behaviour, such as meaningful dispatch.
- **Repetition**: non-trivial code that recurs because of the same knowledge or reason to change may indicate a missing abstraction. Extract or centralise the implementation only when merging lowers total complexity; trivial, incidental repetition, or code that would need a complex Interface to reuse, can stay.
- **Logical Cohesion**: things merged only because they are all "validation", "printing" or "conversion", while containing different knowledge and reasons to change. Judge whether they really share a format, protocol or invariant; don't treat surface similarity as one responsibility, and don't split up genuinely shared knowledge just because the name is generic.
- **Train Wreck / Demeter**: if something like `a.getB().getC().do()` makes the caller depend on another Module's internal layout or call order, check whether the meaningful operation can be handed back to the owner of the knowledge. Chain length is not a violation in itself: fluent Interfaces, immutable values and public data access chains don't necessarily leak internal structure; don't add pass-through methods just to shorten a chain.
- **Common Environment Coupling**: several Modules each interpret or modify shared mutable state, so invariants, transactions or recovery rules have no clear owner. A shared database alone does not prove a violation; check the actual readers and writers, the Contract and rule ownership, and don't mechanically forbid shared data or add a storage layer.
  Also check for undeclared dependencies in global variables, module-level singletons, static fields, shared caches and environment configuration, and for implicit initialisation or call ordering; make ownership of shared state's reads, writes and lifecycle explicit.
- **Conjoined Methods**: if understanding a piece of code requires jumping back and forth between several methods, the split did not form independent abstractions. Don't split methods by code length; extract only when a subtask is complete and independently understandable. When splitting into several public entry points, most callers should need only one of them; otherwise consider merging them back.

## Documentation

- **Comment Repeats Code**: if you could write the same comment just by looking at the adjacent code, delete or rewrite it. Comments should add information the code cannot express directly, such as units, boundaries, invariants, ownership, contracts or design reasons; don't use comments to repeat names, or to paper over vague naming.
- **Hard to Describe**: if the doc comment next to a declaration cannot be complete, clear and concise at the same time, revisit the entity's definition, Interface or variable decomposition. Don't shorten the documentation by omitting preconditions, side effects and the error contract; this is an investigation signal, not a documentation length limit.

## Naming

- **Vague Name**: a name that could mean many different things fails to constrain the reader's understanding and invites misuse. Prefer precise terms that already exist in the project's designated glossary (`GLOSSARY.md` by default for new projects); short names are fine when the local scope is fully visible, but a name must not be broader or more specialised than the entity's actual contract.
- **Hard to Pick Name**: if you can't find a concise, precise and intuitive name, first decide whether the domain term is not yet clear, or the entity mixes several concepts or responsibilities. If it is still hard to name once the term is clear, revisit the representation and the Interface; this is an investigation signal, so don't mechanically split things just to shorten a name.

## Readability

- **Nonobvious Code**: if a reader cannot correctly tell what the code means or does after a quick read, find the missing information. Prefer reducing the knowledge one must hold and following existing conventions, then fill the gap with precise names, types and necessary comments; inherently indirect control flow should make its trigger conditions and contract explicit; don't add abstractions just because the code is unfamiliar.

## Errors and special cases

- **Define errors and special cases out of existence**: check the semantics against the Contract constraints in [SKILL.md](SKILL.md). For example, deleting a nonexistent resource may succeed as a no-op only when the agreement cares about the final "does not exist" state; when the caller needs to know whether anything was actually deleted, keep that distinction. Don't replace a necessary error contract with a catch-all, automatic retry or crash.
- **State after interruption**: when an operation writes persistently or calls an external system, consider an interruption at a point where side effects have happened but success has not yet been reported: what can the caller see, does re-running it take effect twice, and who is responsible for recovery? Write the necessary guarantees next to the public declaration and verify them with failure-path tests; pure computation does not need this check.

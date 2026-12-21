# Deepening

How to deepen a cluster of shallow modules safely, given its dependencies. Assumes the vocabulary in [SKILL.md](SKILL.md): **module**, **interface**, **seam**, **adapter**.

## Confirm the Contract before deepening

- First identify the knowledge, invariants and reasons to change that one Module should own, then choose the scope of the merge; don't assemble it by execution order or code similarity.
- Make the new Interface's preconditions, postconditions, errors, side effects and atomicity explicit, and check them against real callers; don't strengthen preconditions or weaken postconditions on your own. When observable behaviour genuinely must change, confirm the new Contract and the migration scope first.
- Map the behaviour protected by existing tests onto the new Interface, confirm that failure paths and unique regressions have a home, and only then replace the old implementation; don't add unrelated validation or defensive layers in the name of "tightening the contract".

## Dependency categories

The dependency category determines how to test across the seam; it does not by itself decide whether Modules should be merged.

### 1. In-process

Pure computation, in-memory state, no I/O. Parts that share knowledge or reasons to change can be merged directly and tested through the new Interface, with no Adapter needed; having no I/O does not mean they should be merged.

### 2. Local-substitutable

Dependencies that have local test stand-ins (such as PGLite for Postgres, or an in-memory filesystem). A stand-in helps verification but does not prove equivalent production semantics; check the differences against the actual Contract. The deepened Module can use the stand-in through an internal seam; don't expose a port in the external Interface just because tests need it.

### 3. Remote but owned (Ports & Adapters)

Your own services called across a network boundary (microservices, internal APIs). Define a **port** (interface) at the seam. The deep module owns the business logic; the transport is injected as an **adapter**. Tests use an in-memory adapter. Production uses an HTTP/gRPC/queue adapter.

Recommendation shape: *"Define a port at the seam, implement an HTTP adapter for production and an in-memory adapter for testing, so the logic sits in one deep module even though it's deployed across a network."*

### 4. True external (Mock)

Third-party services (Stripe, Twilio, etc.) you don't control. The deepened module takes the external dependency as an injected port; tests provide a mock adapter.

## Seam discipline

- Name the protocol, policy or side effect being isolated, then decide whether to introduce a port. A second implementation can provide evidence, but it is not a threshold.
- **Internal seams vs external seams.** A deep module can have internal seams (private to its implementation, used by its own tests) as well as an external seam at its interface. Don't expose internal seams through the interface just because tests use them.

## Testing strategy: replace, don't layer

- Migrate unique behaviour and failure regressions first, and delete only the shallow-module implementation tests that the new tests have replaced; keep coverage that has not been migrated yet and the Adapter's independent contract tests, and don't delete them just because a new set of tests exists.
- Write new tests at the deepened module's interface. The **interface is the test surface**.
- Tests assert on observable outcomes through the interface, not internal state.
- Tests should survive internal refactors: they describe behaviour, not implementation. If a test has to change whenever the implementation changes, it is testing past the interface.
  This refers to Implementation refactors under an unchanged Contract; a Contract or Adapter protocol change should update the corresponding tests.

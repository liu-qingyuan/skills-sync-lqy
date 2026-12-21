# ADR format

ADRs live in `docs/adr/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Create the `docs/adr/` directory lazily: only when the first ADR actually needs to be written.

## Template

```md
# {Short title of the decision}

{1-3 sentences: what the context is, what we decided, and why.}
```

That's it. An ADR can be a single paragraph. The value of an ADR is in recording *that* a decision was made and *why*, not in filling out a set of fixed sections.

## Optional sections

Add these only when they genuinely add value. Most ADRs won't need them.

- **Status** frontmatter (`proposed | accepted | deprecated | superseded by ADR-NNNN`): useful when a decision may be revisited.
- **Considered Options**: only when the rejected alternatives are worth remembering in the future.
- **Consequences**: only when there are non-obvious downstream effects.

## Numbering

Scan `docs/adr/` for the highest existing number and increment by one.

## When to offer an ADR

All three of these conditions must hold:

1. **Hard to reverse**: changing the decision later is not cheap.
2. **Surprising without context**: a future reader looking at the code will wonder "why was it done this way?"
3. **The result of a real trade-off**: there were genuine alternatives, and you picked the current one for specific reasons.

If a decision is easy to roll back, skip it; if it really needs to change later, just change it. If it isn't surprising, nobody will ask why in the future. If there was no real alternative, there is no need to record "we did the obvious thing."

### What qualifies for an ADR

- **Architectural shape.** For example "We're using a monorepo", "The write model uses event sourcing, the read model is projected into Postgres".
- **Integration patterns between contexts.** For example "Ordering and Billing communicate via domain events, not synchronous HTTP".
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target, and so on; not every library needs recording, only choices that would be costly to replace.
- **Boundary and scope decisions.** For example "Customer data is owned by the Customer context; other contexts may only reference it by ID". An explicit "we won't" is as valuable as a "we will".
- **Deliberate deviations from the obvious path.** For example "We're using hand-written SQL instead of an ORM because X". Anywhere a reasonable reader would default to the opposite choice is worth recording, so the next engineer doesn't "fix" a deliberate design as if it were a problem.
- **Constraints not visible in the code.** For example "Compliance requirements forbid using AWS", "The partner API contract requires response times under 200ms".
- **Rejected alternatives whose rejection is non-obvious.** If you seriously considered GraphQL but picked REST for subtle reasons, record it; otherwise someone will propose GraphQL again in six months.

---
name: wayfinder-lqy-en
disable-model-invocation: true
description: "Plan a large chunk of work that exceeds one agent session: maintain a shared map on the issue tracker and resolve investigation Tickets one at a time until the way to the destination is clear."
---

A loose idea has arrived: it is too big for one agent session, and wrapped in fog. The way from here to the **destination** isn't visible yet. Wayfinding is about finding that way, not charging at the destination. This skill charts the way as a **shared map** on the repo's issue tracker, then works one Decision ticket at a time until the route is clear; it produces decisions, not Ralph implementation Tickets.

The destination varies per effort, and naming it is the first act of charting, because it shapes every Ticket. It might be a spec to hand off and iterate on, a decision to lock before planning, or a change made in place (such as a data-structure migration). The map is domain-agnostic: engineering work, course content, anything that fits the shape.

## Plan, don't do

Wayfinder is **planning** by default: each Ticket resolves one decision, and the map is done when the way is clear, that is, when there are no decisions left before someone actually does the thing. The pull to just do the work usually signals that you have reached the edge of the map and it's time to hand off. An effort can override this in its **Notes**, carrying execution itself into the map; but absent that, produce decisions, not deliverables.

## Refer by name

Every map and every Ticket is an issue, so each has a **name**: its title. Everywhere a human reads (narration, the map's Decisions so far), refer to it by name, not by a bare id, number, or slug. A wall of `#42, #43, #44` is illegible; names read at a glance. The id and URL don't vanish, and the name wraps its link, but they live only inside the name and never stand in for it on their own.

## The Map

The map is a single issue on this repo's issue tracker, labelled `wayfinder:map`, and it is the canonical artifact. Its Tickets are the map's child issues.

The map is an **index**, not a store. It lists the decisions made and points at the Tickets holding the detail; a decision lives in exactly one place, its Ticket. So the map doesn't restate it; it only gists it and links.

**The physical representation of the map, child Tickets, blocking, and frontier queries depends on the tracker.** The issue tracker should already be provided; if not, tell the user to explicitly run `$setup-matt-pocock-skills-lqy-en`. Consult the `Wayfinding operations` section of the tracker doc; LQY stays GitHub-only and does not silently switch to local-markdown.

Maps, Tickets, issue comments, and resolutions are written in English by default. Labels, commands, paths, code identifiers, config keys, and verbatim error text keep their original tokens.

### map body

A low-resolution view of the whole map, loaded once per session. Open Tickets are **not** listed here; they are open child issues, found by query.

```markdown
## Destination

<What reaching the end of this map looks like: the spec, decision, or change this effort is finding its way to. One or two lines; every session orients to it before choosing a Ticket.>

## Notes

<domain; skills every session should consult; standing preferences for this effort>

## Decisions so far

<!-- Index: one line per closed Ticket. Enough to judge relevance, then zoom the link for the detail -->

- [<closed ticket title>](link) — <one-line gist of the answer>

## Not yet specified

<!-- See "Fog of war": in-scope fog you can't ticket yet; graduates as the frontier advances -->

## Out of scope

<!-- See "Out of scope": work ruled beyond the destination; closed, never graduates -->
```

### Tickets

Each Ticket is a **child issue** of the map; the tracker's issue id is its identity. The body is the question, sized to one 100K token agent session:

```markdown
## Question

<the decision or investigation this ticket resolves>
```

Each Ticket carries one `wayfinder:<type>` label, one of `research`, `prototype`, `grilling`, `task` (see [Ticket Types](#ticket-types)). The map and its decision Tickets carry only wayfinder labels; they must not get triage states such as `ready-for-agent`, and they do not enter the Ralph backlog.

Before doing any work, a session **claims** a Ticket by assigning it to the dev driving the map, so concurrent sessions skip it. The assignee itself is the claim: an open, unassigned Ticket is unclaimed.

Blocking uses the tracker's **native** dependency relationship. This matters because it visualizes the frontier in the tracker's own UI, so people can see what's takeable without opening the map. Only a tracker lacking native blocking falls back to a body convention. A Ticket is **unblocked** once all Tickets blocking it are closed; the **frontier** is the open, unblocked, unclaimed children, the edge of the known.

The answer isn't part of the body; it is recorded at resolution (see [Work through the map](#work-through-the-map)). Assets created while resolving a Ticket are linked from the issue, not pasted in.

## Ticket Types

Every Ticket is either **HITL** (human in the loop, completed with a human who speaks for themselves) or **AFK** (driven by the agent alone). A HITL Ticket can only be resolved through live exchange; the agent must not answer the human's side on their behalf (a grilling agent that answers its own questions is already broken).

- **Research** (AFK): Read primary docs, APIs, or local material, keep sourced Markdown findings, and reference them from the Ticket. When available, delegate an independent read-only investigation with a fresh context that does not inherit the current conversation; otherwise investigate yourself, without forcing multiple agents or a branch. When the user explicitly chooses a research branch, it is not merged into main and no PR is opened; pushing still follows the user's authorization.
- **Prototype** (HITL): Raise the fidelity of the discussion by making a cheap, rough, concrete artifact, such as an outline, rough take, stub, or UI/logic code created via `/prototype-lqy-en`. Link the prototype as an asset. Use when the key question is "how should it look" or "how should it behave".
- **Grilling** (HITL): Conversation via the `/grilling-lqy-en` and `/domain-modeling-lqy-en` skills, asking in rounds along the current frontier. The default type.
- **Task** (HITL or AFK): Manual work that must be done before a **decision** can be made; there is nothing in it to decide, prototype, or research, but the discussion is blocked on it. For example, signing up for a service so its API can be evaluated, provisioning access, or migrating data so its shape can be seen. This is the only type that "does" rather than "decides"; it earns its place only by unblocking a decision, not by delivering the destination. AFK when the agent can drive it alone; otherwise give the human a precise checklist. Resolve when the work is done; the answer records what was done and the facts later Tickets depend on (credential location, new URLs, row counts, etc.).

## Fog of war

The map is _deliberately_ incomplete: don't chart what you can't yet see. Beyond the live Tickets lies the **fog of war**: you can dimly see decisions and investigations that are coming but can't pin them down yet, because they hang on questions still open. Resolving a Ticket clears the fog ahead of it, graduating what is now specifiable into new Tickets, one at a time, until the way to the destination is clear and no Tickets remain.

The map's **Not yet specified** section is where this low-resolution view is written down: suspected questions, areas to revisit later. It is the unknown frontier toward the destination; everything here is in scope, just not sharp enough to become a Ticket. Record it as loosely as the current view allows; it also gives collaborators a signpost of where the effort is heading.

**Fog or ticket?** The test is whether you can state the question precisely now, not whether you can answer it now.

- **Ticket when** the question is already sharp, even if it's blocked and you can't act on it yet.
- **Not yet specified when** you can't yet phrase the question that sharply. Don't pre-slice the fog into Ticket-sized pieces; fog is coarser than a Ticket, and one patch may graduate into several Tickets once the frontier reaches it, or into none.

**Not yet specified** excludes what's already decided (Decisions so far), live Tickets, and out of scope (next section).

## Out of scope

Fog only gathers toward the destination. The destination fixes the scope, so work beyond it is **out of scope**; it isn't fog, and it doesn't belong in **Not yet specified**. It has its own **Out of scope** section on the map: work you've consciously ruled out of _this_ effort. Scope, not sharpness, decides it here.

Out-of-scope work never graduates; the frontier stops at the destination. So it only comes back if the destination is redrawn, and then as a new effort, not a resumption of the old one.

Ruling something out of scope is a scoping act, not a step on the route. When an existing Ticket turns out to sit beyond the destination (mis-included while charting, or exposed by a resolution), **close it** (a closed Ticket is unambiguously off the frontier) and leave one line in the **Out of scope** section: the gist plus why it's out of scope, linking the closed Ticket. It does not go into **Decisions so far**, which records the route actually walked; a scope boundary isn't a step on the route.

## Invocation

Two modes. Either way, **resolve at most one Ticket per session.**

### Chart the map

The user invokes with a loose idea.

1. **Name the destination.** Run a `/grilling-lqy-en` and `/domain-modeling-lqy-en` session to pin down what this map is finding its way to: the spec, decision, or change. The destination fixes the scope, so it's settled first.
2. **Map the frontier.** Grill again, but this time **breadth-first**: fan out across the whole space rather than digging deep on one thread, surfacing open decisions and the first steps takeable now. **If this surfaces no fog**, the way to the destination is already clear and the whole journey is small enough for one session; you don't need a map. Stop and ask the user how they'd like to proceed.
3. **Create the map** (label `wayfinder:map`): fill in Destination and Notes, leave Decisions-so-far empty, and sketch the fog into **Not yet specified**.
4. **Create the tickets you can specify now** as child issues of the map; then wire blocking edges in a **second pass** (issues need ids before they can reference each other). Write cross-references only once you have the real ids; do not use `#<n>` placeholders up front, which link to unrelated issues. Wiring sorts them into the frontier and the blocked; everything you can't yet specify stays in the fog, i.e. the **Not yet specified** section.
5. Stop. Charting the map is one session's work; do not resolve Tickets at the same time.

### Work through the map

The user invokes with a map (URL or number). A Ticket is **optional**; if none is given, you pick the next decision, not the user.

1. Load the **map**: the low-resolution view, not every Ticket body.
2. Choose the Ticket. If the user named one, use it. Otherwise take the first frontier Ticket in order. **Claim it**: assign it to yourself before any work.
3. Resolve it, **zooming as needed**. Fetch the full body of related or closed Tickets only when needed; invoke the skills the `## Notes` block names. When in doubt, use `/grilling-lqy-en` and `/domain-modeling-lqy-en`.
4. Record the resolution: post the answer as a **resolution comment**, **close** the issue, and append a context pointer to the map's Decisions-so-far.
5. Add newly surfaced Tickets (create, then wire); graduate fog whose answer has become specifiable, and once graduated, clear it from **Not yet specified** so it lives only as the new Ticket. If the answer reveals that a Ticket (this one or another) sits beyond the destination, rule it out of scope rather than resolving it along the route. If the decision invalidates other parts of the map, update or delete those Tickets.

The user may run unblocked Tickets in parallel, so expect other sessions to be editing the tracker concurrently.

---
name: prototype-lqy-en
description: Build a throwaway prototype to clarify a design question, either a runnable terminal app for state/business-logic questions or a set of switchable UI variants.
---

# Prototype

A prototype is **throwaway code that answers a question**. The question decides the shape of the prototype.

## Pick a branch

First identify which question you are answering, using the user's prompt and the surrounding code; if the user is around, you can also just ask:

- **"Is this logic / state model right?"** → [LOGIC.md](LOGIC.md). Build a small interactive terminal app that drives the state machine by hand, covering cases that are hard to reason through on paper.
- **"What should this look like?"** → [UI.md](UI.md). Generate several radically different UI variants on a single route, switchable via a URL search param and a floating bottom bar.

The two branches produce completely different artifacts; picking the wrong one wastes the whole prototype. If the question is genuinely unclear and the user can't be reached, default to the branch that better matches the surrounding code (backend module → logic; page or component → UI), and state that assumption at the top of the prototype.

## Rules that apply to both branches

1. **Treat it as disposable code from the start, and mark it clearly.** Put the prototype code close to where it will actually be used (next to the module or page it is prototyping), so the context is obvious at a glance; but name it so a casual reader can tell it is a prototype, not production code. Throwaway UI routes follow the project's existing routing convention; do not invent a new top-level structure.
2. **Runnable with one command.** Use a command supported by the project's existing task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. The user should be able to start it without thinking.
3. **No persistence by default.** State lives in memory. Persistence is something the prototype _checks_, not something it should depend on. If the question explicitly involves a database, use a scratch database or a local file with an explicit `PROTOTYPE — erase me` name.
4. **Skip the polish.** Beyond what makes the prototype _run_, write no tests, error handling, or abstractions. The point is to learn the answer quickly and then delete it.
5. **Surface the state.** After every action (logic) or every variant switch (UI), print or render the full relevant state so the user can see exactly what changed.
6. **Delete or absorb it when done.** Once the prototype has answered its question, either delete it or fold the validated decision into the real code; don't leave it to rot in the repo.

## When done

The only thing worth keeping from a prototype is the _answer_. Record the answer together with the question it answered in a durable place: a commit message, an ADR, an issue, or a `NOTES.md` next to the prototype. If the user is around, a quick conversation is enough to record it; if not, leave a placeholder so they (or you in the next round) can fill in the conclusion before the prototype is deleted.

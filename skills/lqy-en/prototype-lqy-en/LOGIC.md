# Logic prototype

A small interactive terminal app that lets the user drive a state model by hand. Use it when the question is about **business logic, state transitions, or data shape**: the kind of thing that looks reasonable on paper but only reveals what's wrong once you push real cases through it.

## When this is the right shape

- "I'm not sure whether this state machine handles the edge case of X then Y."
- "Can this data model really represent the case where..."
- "I want to get a feel for what shape the API should have before writing it."
- Any situation where the user wants to **press keys and watch the state change**.

If the question is "what should this look like", this is the wrong branch. Use [UI.md](UI.md).

## Process

### 1. State the question

Before writing code, write down the state model and question you are prototyping. It can be a paragraph in the prototype's README or a comment at the top of the file. A logic prototype that answers the wrong question is pure waste; make the question clear so it can be checked later, whether the user is watching now or comes back to it AFK later.

### 2. Pick the language

Use the language the host project already uses. If the project has no obvious runtime (e.g. a docs repo), ask the user.

Match the project's existing tooling conventions; don't add a package manager or runtime just for the prototype.

### 3. Isolate the logic in a portable module

Put the actual logic (the part that answers the question) behind a small, pure interface that can later be lifted out and dropped into the real codebase. The outer TUI is throwaway; the logic module shouldn't be.

The right shape depends on the question:

- **A pure reducer**: `(state, action) => state`. A good fit when actions are discrete events and state is a single value.
- **A state machine**: explicit states and transitions. A good fit when "which actions are even allowed right now" is part of the question.
- **A small set of pure functions over a plain data type.** A good fit when there is no implicit current state, only transformations.
- **A class or module with a clear method surface**, for when the logic genuinely owns ongoing internal state.

Pick the shape that best fits the question, *not* the one that's easiest to wire to a TUI. Keep it pure: no I/O, no terminal code, no `console.log` driving control flow. The TUI imports and calls it; don't let dependencies flow the other way.

This is what keeps the prototype valuable after it's over. Once the question is answered, the validated reducer / machine / function set can be promoted into a real module, and the TUI shell gets deleted.

### 4. Build the minimal TUI that surfaces the state

Make it a **lightweight TUI**: clear the screen every turn (`console.clear()` / `print("\033[2J\033[H")` / equivalent) and re-render the whole frame. The user should always see one stable view, not an ever-growing scrolling log.

Each frame contains two parts, in order:

1. **Current state**, pretty-printed and easy to diff (one field per line, or formatted JSON). Use **bold** for field names or section headings, and **dim** for less important context (timestamps, IDs, derived values). Raw ANSI escape codes are enough: `\x1b[1m` bold, `\x1b[2m` dim, `\x1b[0m` reset. Don't pull in a styling library unless the project already has one.
2. **Keyboard shortcuts**, listed at the bottom: `[a] add user  [d] delete user  [t] tick clock  [q] quit`. You can bold the keys and dim the descriptions, or the other way round, as long as it reads clearly.

Behavior:

1. **Initialize state**: an in-memory object/struct. Render the first frame on startup.
2. **Read one key (or one line) at a time** and dispatch it to a handler that changes the state.
3. **Re-render** the full frame after every action: replace, don't append.
4. **Loop until quit.**

The whole frame should fit on one screen.

### 5. Make it run with one command

Add the script to the project's existing task runner (`package.json` scripts, `Makefile`, `justfile`, `pyproject.toml`). The user should be able to run `pnpm run <prototype-name>` or the equivalent, without remembering a path.

If the host project has no task runner, put the command at the top of the prototype's README.

### 6. Hand it over

Give the user the run command. They'll drive it themselves; the really valuable moments are when they say "wait, that shouldn't happen" or "huh, I thought X would be different". Those are bugs in the _idea_, and they are the whole point of the prototype. If they want new actions, keep adding them. Prototypes evolve.

### 7. Capture the answer

Once the prototype has done its job, the answer to the question is the only thing worth keeping. If the user is around, ask what it taught them. If not, leave a `NOTES.md` next to the prototype so the answer can be filled in before the prototype is deleted (you can fill it in yourself if you watched the session).

## Anti-patterns

- **Don't add tests.** A prototype that needs tests is no longer a prototype.
- **Don't wire it to a real database.** Use in-memory storage unless the question is specifically about persistence.
- **Don't generalize.** No "what if we need to support X later". The prototype answers one question.
- **Don't mix the logic and the TUI.** If the reducer / state machine references `console.log`, prompts, or terminal escape codes, it is no longer portable. Keep the TUI as a thin shell outside the pure module.
- **Don't ship the TUI shell to production.** The shell is optimized for a human driving it by hand in a terminal. The logic module behind it is the part worth keeping.

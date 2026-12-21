# UI prototype

Generate **several radically different UI variants** on a single route, switchable from a floating bottom bar. The user flips back and forth in the browser, picks one (or takes pieces from several), and then throws the rest away.

If the question is about logic/state rather than what the interface looks like, this is the wrong branch. Use [LOGIC.md](LOGIC.md).

## When this is the right shape

- "What should this page look like?"
- "I want to see a few dashboard options before committing."
- "Try different layouts for the settings page."
- Whenever the user might otherwise spend a whole day wavering between three vague models in their head.

## Two sub-shapes: strongly prefer sub-shape A

A UI prototype is much easier to judge when it sits inside the rest of the application: real header, real sidebar, real data, real density. An isolated throwaway route is a vacuum: every variant can look fine on its own. Whenever there is a reasonable existing page to host the variants, default to sub-shape A. Use sub-shape B only when the prototype genuinely has no suitable home.

### Sub-shape A: adjust an existing page (preferred)

The route already exists. Variants render on **the same route**, controlled by a `?variant=` URL search param. Keep the existing data fetching, params, and auth; only swap the rendering. This is the default; use it unless there's a clear reason not to.

If the prototype targets something that doesn't have its own page yet but "would naturally live inside a page" (a new section of a dashboard, a new card on the settings page, a new step in an existing flow), it is still sub-shape A. Mount the variants inside the host page.

### Sub-shape B: a new page (last resort)

Use this option only when the surface being prototyped genuinely has no existing page to hold it, e.g. an entirely new top-level surface, or a flow that can't be embedded anywhere sensible.

Create a **throwaway route** following the project's existing routing convention; don't invent a new top-level structure. Name it so it's obviously a prototype (e.g. include `prototype` in the path or file name). Use the same `?variant=` pattern.

Before settling on sub-shape B, sanity-check: is there really no existing page it could be embedded in? An empty route hides design problems that a route with real content would expose.

Both sub-shapes use the same floating bottom bar.

## Process

### 1. State the question and pick N

Default to **3 variants**. Beyond 5 it gets hard to keep them genuinely different and they turn into noise, so cap it at 5.

Write the plan in one line, in the prototype's location or a top-of-file comment:

> "Three variants of the settings page, switched via `?variant=` on the existing `/settings` route."

This step works whether or not the user is around to push back.

### 2. Generate radically different variants

Draft each variant. Hold each one to:

- The page's purpose and the data it can access.
- The project's component library / styling system (TailwindCSS, shadcn, MUI, plain CSS, etc.).
- A clear exported component name, e.g. `VariantA`, `VariantB`, `VariantC`.

Variants must be **structurally different**: different layout, different information hierarchy, different primary action entry point, not just different colors. Three slightly tweaked card grids are not a UI prototype; they're wallpaper. If two drafts are too similar, redo one of them with explicit "do not use a card grid" guidance.

### 3. Wire them together

Create a switcher component on the route:

```tsx
// pseudo-code — adapt to the project's framework
const variant = searchParams.get('variant') ?? 'A';
return (
  <>
    {variant === 'A' && <VariantA {...data} />}
    {variant === 'B' && <VariantB {...data} />}
    {variant === 'C' && <VariantC {...data} />}
    <PrototypeSwitcher variants={['A','B','C']} current={variant} />
  </>
);
```

For sub-shape A (existing page): keep all existing data fetching above the switcher; each variant changes only the rendered subtree.

For sub-shape B (new page): the throwaway route under `/prototype/<name>` mounts the same switcher.

### 4. Build the floating switcher

Put a small fixed-position bar at the bottom center of the screen with three parts:

- **Left arrow**: cycles to the previous variant (wrapping around at the end).
- **Variant label**: shows the current variant key and, if the variant exports a name, that too. E.g. `B — Sidebar layout`.
- **Right arrow**: cycles to the next variant (wrapping around at the end).

Behavior:

- Clicking an arrow updates the URL search param (use the framework router: `router.replace` on Next, `navigate` on React Router, etc.), so variant links are shareable and stable across reloads.
- Keyboard: the `←` and `→` arrow keys also cycle. Don't intercept arrow keys when focus is on an `<input>`, `<textarea>`, or `[contenteditable]`.
- Make it visually distinct from the page (e.g. a high-contrast pill, a subtle shadow), so it's obviously not part of the design being evaluated.
- Hide it in production builds: gate it on `process.env.NODE_ENV !== 'production'` or an equivalent check, so an accidentally merged prototype can't ship the switcher bar to users.

Put the switcher in a single shared component so both sub-shapes can reuse it. Place it wherever the project's shared UI usually lives.

### 5. Hand it over

Give the URL (and the `?variant=` keys). The user will flip through when they have time. The most valuable feedback is usually **"I want B's header plus C's sidebar"**: that's the design they actually want.

### 6. Capture the answer and clean up

Once a variant wins, record which one won and why (commit message, ADR, issue; or a `NOTES.md` next to the prototype if the user isn't around). Then:

- **Sub-shape A**: delete the losing variants and the switcher; fold the winner into the existing page.
- **Sub-shape B**: promote the winning variant to a real route; delete the throwaway route and the switcher.

Don't leave variant components or the switcher lying around in the repo. They rot quickly and confuse the next reader.

## Anti-patterns

- **Variants that differ only in color or copy.** That's tweaking, not prototyping. Real variants diverge in structure.
- **Sharing too much code between variants.** A shared `<Header>` is fine; a shared `<Layout>` defeats the purpose of the prototype. Each variant should be free to throw away the layout.
- **Wiring variants to real writes.** Read-only prototypes are fine. If a variant needs to write, point it at a stub; the question is "what should it look like", not "does the backend work".
- **Pushing the prototype straight to production.** The variant code was written under prototype constraints (no tests, minimal error handling). Rewrite it properly when folding it into real code.

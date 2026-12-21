# Domain docs

This project uses a single domain context: the root `GLOSSARY.md` is the domain glossary and `docs/adr/` holds architecture decisions.

Read these files before starting related work; if they do not exist, continue quietly and do not create empty docs up front. Once terms or decisions are settled, `domain-modeling-lqy-en` maintains them as needed.

When setup finds an existing domain configuration or only a legacy `CONTEXT.md`, keep its authoritative path and adjust this doc accordingly; do not rename it automatically or create a second glossary. New projects default to `GLOSSARY.md`.

Use the glossary's vocabulary for domain concepts; when something conflicts with an existing ADR, point it out explicitly rather than silently overriding it.

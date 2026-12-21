# Domain glossary format

New projects use `GLOSSARY.md`; older projects write to the same document they have already designated, and are not migrated automatically because of this format note.

```markdown
# {Domain name}

{One or two sentences describing the domain and its scope.}

## Language

**Order**:
{Define what it is, in one or two sentences.}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a **Customer** for an **Order** after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places an **Order**.
_Avoid_: Client, buyer, account
```

- Pick one canonical name per concept; other easily confused names can go under `_Avoid_`.
- When a definition mentions another glossary term, bold it (e.g. `**Order**`), and use the surrounding sentence to explain how they relate.
- Record only real domain concepts; do not copy general programming vocabulary, code, specs, or implementation decisions.
- Group concepts only when they naturally form groups; otherwise keep the list flat.
- Multi-domain projects index each domain glossary through an explicit `GLOSSARY-MAP.md` (or an existing, unmigrated map); read only the domains relevant to the current topic.
- If there is no glossary, create it only once the first concept is clear; do not create empty directories or multiple documents in advance.

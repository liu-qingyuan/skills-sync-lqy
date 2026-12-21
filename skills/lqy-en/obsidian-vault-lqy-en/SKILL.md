---
name: obsidian-vault-lqy-en
disable-model-invocation: true
description: Search, create and manage notes in the Obsidian vault with wikilinks and index notes. Use when the user wants to find, create or organize Obsidian notes.
---

# Obsidian Vault

## Vault location

`/mnt/d/Obsidian Vault/AI Research/`

Mostly flat at the root.

## Naming conventions

- **Index notes**: aggregate related topics (e.g. `Ralph Wiggum Index.md`, `Skills Index.md`, `RAG Index.md`)
- **Title Case** for all note names
- No folders for organization - use links and index notes instead

## Linking

- Use Obsidian `[[wikilinks]]` syntax: `[[Note Title]]`
- Notes link to dependencies/related notes at the bottom
- Index notes are just lists of `[[wikilinks]]`

## Workflows

### Search for notes
```bash
# Search by filename
find "/mnt/d/Obsidian Vault/AI Research/" -name "*.md" | grep -i "keyword"

# Search by content
grep -rl "keyword" "/mnt/d/Obsidian Vault/AI Research/" --include="*.md"
```
Or use Grep/Glob tools directly on the vault path.

### Create a new note

1. Use **Title Case** for the filename
2. Write the content as a unit of learning (per the vault rules)
3. Add `[[wikilinks]]` to related notes at the bottom
4. If it is part of a numbered sequence, use the hierarchical numbering scheme

### Find related notes

Search the vault for `[[Note Title]]` to find backlinks:
```bash
grep -rl "\\[\\[Note Title\\]\\]" "/mnt/d/Obsidian Vault/AI Research/"
```
### Find index notes
```bash
find "/mnt/d/Obsidian Vault/AI Research/" -name "*Index*"
```


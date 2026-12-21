---
name: pr-lqy-en
description: "Write or update a PR body: explain the change with a minimal visual summary, give Before/After verification evidence, and state rollback difficulty and blast radius."
metadata:
  credits:
    author: Dex Horthy
    skill: show-me
    url: https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md
---

# PR Body

Responsible only for the body; it does not create, publish, or merge PRs, and does not change Ralph's issue / Git contract or the direct commit/push policy.

Read the domain glossary the project explicitly designates; `GLOSSARY.md` by default for new projects. Express things briefly in the project's vocabulary, and do not repeat details the diff already shows.

```markdown
## Summary

<minimal diagram, pseudocode, call tree, file tree, or diff sketch>

## Evidence

- **Before:** <actual behavior or failing test before the change>
- **After:** <actual behavior or passing test after the change>

## Merge Danger

**Door:** <one-way or two-way>

**Blast Radius:** <affected callers, data, or features>
```

## Summary

Pick the smallest view that explains the key change: pseudocode for algorithms, a call tree for call order, a file tree for responsibilities, Mermaid for interactions, and a diff for local changes to existing structure. Do not generate every view for the sake of format; put necessary text right next to the visual it supports.

## Evidence

Cite commands, results, tests, or screenshots from real execution. For visual changes, prefer before/after screenshots the existing environment can provide; for non-visual changes, use the most relevant tests and run results.

For checks that were not run, explicitly write "Not verified" and the reason; do not fabricate before-change results, and do not damage real data or production code to produce evidence. When showing credentials, hide only the real secret values in the displayed copy, and keep the original evidence and local reproduction inputs intact.

## Merge Danger

- **two-way**: can be rolled back cheaply; state how to roll back.
- **one-way**: involves data deletion, irreversible external operations, or costly recovery; state the irreversible parts.
- **Blast Radius**: name the specific scope of impact; if information is insufficient, write unknown, and do not substitute "small change" for analysis.

Write only enough evidence and risk for a person to judge; do not add release steps, security remediation, or a full engineering process.

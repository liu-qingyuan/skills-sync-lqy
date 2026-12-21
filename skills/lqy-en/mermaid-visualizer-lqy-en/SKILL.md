---
name: mermaid-visualizer-lqy-en
description: Turn text content into professional Mermaid diagrams suited to presentations and documentation. Use when the user asks to visualize a concept, create a flowchart, or generate a diagram from text. Supports flows, system architecture, comparisons, mind maps, and more, with built-in guards against common syntax errors.
---

# Mermaid Visualization

## Workflow

1. Understand the content and the usage context; identify entities, relationships, order, hierarchy, states, and comparisons.
2. Choose the diagram type that best expresses the content's structure; when unsure, use a flowchart.
3. Apply the layout, detail level, and style the user specified; otherwise use the defaults.
4. Generate Mermaid code that highlights the main path, merges trivial nodes, and avoids decorative complexity.
5. After validating syntax and readability, output it in a `mermaid` code fence.

## Choosing a diagram

| Content structure | Diagram type |
| --- | --- |
| Steps, decisions, workflows, system architecture | Flowchart `flowchart TB/LR` |
| Iteration, feedback, continuous improvement | Flowchart with feedback links |
| Comparison of two or more options | Flowchart with parallel groups |
| Parent-child hierarchy, knowledge taxonomy | Mind map `mindmap` |
| Interactions between participants over time | Sequence diagram `sequenceDiagram` |
| States and lifecycle transitions | State diagram `stateDiagram-v2` |

## Defaults

- Layout: vertical `TB`; use `LR` when a horizontal layout is clearer.
- Detail: `standard`; keep only the labels and notes needed to understand the relationships.
- Style: `professional`; use consistent semantic colors and a clear hierarchy.
- Compatibility: prefer Mermaid syntax supported by both GitHub and Obsidian.

The user may specify:

- Direction: `TB`, `LR`, `RL`, `BT`.
- Detail: `simple`, `standard`, `detailed`, `presentation`.
- Style: `minimal`, `professional`, `colorful`, `academic`.
- Title, step numbering, and legend.

## Syntax guardrails

- Every Mermaid code block starts with a diagram type declaration, such as `flowchart TB`.
- Nodes and subgraphs use stable IDs; display names are only for labels.
- Subgraphs whose names contain spaces use `subgraph id["Display Name"]`.
- Links always reference IDs, never display text directly.
- Avoid "number + period + space" in node text, which may be parsed as a Markdown list.
- Quote text containing spaces or special characters; avoid characters that easily cause parsing ambiguity.
- Do not use emoji in node text; use text labels or color coding instead.
- Validate every Mermaid code block before output; never present unvalidated syntax as an example.

When you need details on node shapes, arrows, subgraphs, styling, layout, common patterns, or troubleshooting, read the [Mermaid syntax rules reference](references/syntax-rules.md).

## Output

- Give renderable Mermaid code directly.
- Add a short structural explanation only when it helps understanding.
- When the user specifies a platform, choose syntax according to the Mermaid version that platform supports.

# Mermaid Syntax Reference

When you need to choose specific syntax or troubleshoot rendering, read the relevant section.

## Diagram declaration

Every Mermaid code block must first declare the diagram type. Flowcharts use:

```mermaid
flowchart TB
    A[Start] --> B[End]
```

Common directions:

| Direction | Meaning |
| --- | --- |
| `TB` or `TD` | Top to bottom |
| `BT` | Bottom to top |
| `LR` | Left to right |
| `RL` | Right to left |

## Nodes

```mermaid
flowchart TB
    A[Rectangle]
    B(Rounded rectangle)
    C([Stadium])
    D((Circle))
    E>Asymmetric]
    F{Decision}
    G{{Hexagon}}
    H[/Parallelogram/]
    I[(Database)]
    J[/Trapezoid\]
```

- Use stable, short IDs and link through them: `A --> B`.
- Quote labels containing spaces or special characters: `A["Display text"]`.
- Avoid the `1. Step` form, which may be parsed as a Markdown list; use `Step 1`, `(1) Step`, or `1.Step` instead.
- Keep labels short; when there is too much content, split nodes instead of relying on complex line breaks.

## Subgraphs

When the name contains spaces, give the subgraph a separate ID and display name. Prefer linking to specific nodes inside the subgraph.

```mermaid
flowchart TB
    subgraph input["Input stage"]
        direction LR
        A[Receive] --> B[Validate]
    end

    subgraph output["Output stage"]
        C[Process] --> D[Return]
    end

    B --> C
```

Avoid more than two levels of nesting; for deeper hierarchies, splitting the diagram is usually clearer.

## Links

```text
A --> B          solid arrow
A -.-> B         dotted arrow
A ==> B          thick arrow
A <--> B         bidirectional solid
A ~~~ B          invisible link, layout only
```

Labels, chained links, and multi-target links:

```mermaid
flowchart LR
    A -->|Success| B --> C
    A -.->|Optional| D
    C --> E & F
```

## Styling

Use styling only when it conveys meaning, and keep the same color for the same meaning. Use `classDef` for repeated styles:

```mermaid
flowchart LR
    A[Start] --> B{Check}
    B -->|Pass| C[Done]
    B -->|Fail| D[Fix]

    classDef success fill:#d3f9d8,stroke:#2f9e44,stroke-width:2px
    classDef warning fill:#fff4e6,stroke:#e67700,stroke-width:2px
    class A,C success
    class B,D warning
```

A single node can use:

```text
style A fill:#d3f9d8,stroke:#2f9e44,stroke-width:2px
```

## Common patterns

Feedback loop:

```mermaid
flowchart TB
    A[Input] --> B[Process] --> C[Output]
    C -.->|Feedback| A
```

Parallel groups:

```mermaid
flowchart TB
    Start[Start]

    subgraph left["Option A"]
        A1[Step A1] --> A2[Step A2]
    end

    subgraph right["Option B"]
        B1[Step B1] --> B2[Step B2]
    end

    Start --> A1
    Start --> B1
```

## Other diagram skeletons

Sequence diagram:

```mermaid
sequenceDiagram
    participant U as User
    participant S as Service
    U->>S: Request
    S-->>U: Response
```

State diagram:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: Start
    Running --> Idle: Done
```

Mind map:

```mermaid
mindmap
    root((Topic))
        Branch A
            Child A1
        Branch B
```

## Troubleshooting

| Symptom | Common cause | Fix |
| --- | --- | --- |
| `No diagram type detected` | Missing diagram declaration | Add a declaration such as `flowchart TB` on the first line |
| `Unsupported markdown: list` | Label contains `number + period + space` | Use `Step 1`, `(1)`, or remove the space |
| Subgraph fails to parse | A name with spaces used directly as the ID | Use `subgraph id["Display Name"]` |
| Node or link fails to parse | Display text referenced, or label contains ambiguous characters | Link node IDs and quote labels |
| Rendering differs across platforms | Different Mermaid versions | Use basic syntax the target platform supports and verify on that platform |

Before output, confirm the code block has a diagram declaration, all links reference defined IDs, and the Mermaid code actually parses.

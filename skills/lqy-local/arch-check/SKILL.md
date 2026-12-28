---
name: arch-check
description: Read-only analysis of the current or a specified project that produces a clickable architecture map; uses source code, dependency rules and complexity metrics to locate problems.
---

# arch-check

By default, analyse the caller's project, not the tool repository. Follow the target project's conventions, and don't execute its code, tests or install scripts. Use a trusted checkout (default `$HOME/work/arch-check`, overridable with `ARCH_CHECK_HOME`); if Node, GitNexus or the required Python 3 is missing, say so and don't install it automatically.

Use this skill's [scripts/arch-check](scripts/arch-check) as `AC`, and create a new `OUT` outside the source tree:

1. `"$AC" guide` reads the report protocol; `"$AC" prepare "$TARGET" "$OUT/facts"` collects the facts; `"$AC" source "$OUT/facts" RELATIVE_PATH` prints one file from the snapshot.
2. In the current session, read this snapshot and write `$OUT/report.json` according to the protocol. Explain responsibilities, Interfaces, Contracts and collaboration with real symbols and exact quotes; keep inferences separate from observed facts, and don't make the user fill in the JSON.
3. `"$AC" publish "$OUT/facts" "$OUT/report.json" "$OUT/view"`. Open `view/index.html`, check the project, optional modules and evidence, and return the page's absolute path, the findings and the uncovered scope.

**Checks on demand:** when there are declarations and rules, use `lint TARGET DECLARATIONS RULES`, keeping the receipt and exit code (1 means violations, 2 means insufficient coverage, 3 or higher means the check did not run properly); attach only receipts that match the snapshot to the map. Use `compare BEFORE AFTER` to view Python complexity; for a single version, report only the current metrics. Distinguish machine-checked violations, metric signals, source-code suspicions and runtime reproductions; don't give an overall architecture score.

**Optional, after publishing (needs archify 3.5.0):** the default location is `$HOME/.local/share/archify-3.5.0/archify`, overridable with `ARCHIFY_HOME`; if it is missing, say so and don't download it.

- Code health, for complex functions, import cycles, very long files and exact call lines: `"$AC" health "$OUT/view" "$OUT/health.json"`. For exact Java call lines, append the path of a JDK 17+ `java`. Findings are metric signals, not defects; also report the files the receipt marks as not fully checked. Tell the user to load the receipt in the page: 「项目与分析 → 载入当前项目的代码健康收据」.
- A structure diagram to send to someone, as one offline HTML file: `"$AC" diagram "$OUT/view" "$OUT/diagram.html"`. archify may refuse a crowded map; report that instead of dropping Modules.

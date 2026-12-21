# Splitting runtime units

Module boundaries and the boundaries of runtime units (processes, services, packages, lazy-loaded chunks, deployment units) are two different things. Settle the Modules and Interfaces first, then decide the runtime units; hard hardware or platform constraints (a memory ceiling, a GPU requirement) are written into the Spec as known constraints.

- Put split points on Seams where both the number of calls and the data volume are small and the data is already compact. Modules that call each other frequently or exchange a lot of data go in the same runtime unit, to avoid round trips across units.
- Only optional and one-off features are worth loading on demand; don't split out features that are only a few lines.
- A stateless shared Module can be built into several runtime units while keeping a single copy of the source; one with mutable shared state cannot be duplicated this way.
- When splitting across a network, treat it as "Remote but owned" in [DEEPENING.md](DEEPENING.md); the split does not change the Module's Interface.
- Without measurement evidence, don't split or merge runtime units for performance: get it running first, then adjust after measuring.

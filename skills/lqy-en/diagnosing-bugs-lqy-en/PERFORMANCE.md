# Performance optimization

Get a correct, repeatable baseline and measurement first, then optimize; the target and metrics (latency, memory, throughput) come from the user or the contract, not from you.

- Pick targets by their actual share in the profile, not by code size or intuition. A module that accounts for only a tiny part of the total cannot change the whole, however much it is sped up locally; look at both its own time and how often it is called.
- Compare each candidate's expected gain with the cost of the change; skip anything whose gain doesn't cover its cost.
- Look for fixes in this order, and stop at the first level that is enough:
  1. Remove unnecessary work: repeated computation, repeated calls, repeated format conversion or I/O. When caching, include the inputs that would invalidate the result (rules, version, config) in the key.
  2. Change the algorithm, data structure, or implementation language inside the Module, keeping the Interface unchanged.
  3. Change the structure: merge Modules, reduce layers, change the communication style or unit of execution (see PACKAGING.md in `codebase-design-lqy-en`). Do this only when the first two levels are not enough and measurement shows significant cross-module overhead.
- One change at a time; after each change, run regression tests and measure again. Bottlenecks move, so profile again for the next round. Revert when the gain isn't worth the added coupling or complexity.

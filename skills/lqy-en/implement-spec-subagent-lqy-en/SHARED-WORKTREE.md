# Shared worktree

Applies when workers and the integrator share the same worktree.

- Only put clearly disjoint small tasks into a shared worktree; state each worker's write files at dispatch.
- Shared workers do not touch Git/the index; they only hand back the actual files and evidence. When they need to change shared files or config, they hand it back to the integrator for serial handling.
- Before delivery, writes in that worktree must have **all finished or been paused by coordination**; only then pin the delivery batch snapshot.
- During review, fixes, verification and Git delivery, do not resume concurrent writes in that worktree; resume writes and backfill dispatches only after close-out.

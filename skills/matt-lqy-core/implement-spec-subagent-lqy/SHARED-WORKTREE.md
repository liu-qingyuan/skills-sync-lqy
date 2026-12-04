# 共享 worktree

有 worker 与整合者共享同一 worktree 时适用。

- 只把明确不相交的小任务放进共享 worktree；派发时写明每个 worker 的写入文件。
- 共享 worker 不操作 Git/index，只交回实际文件与证据；需要改共享文件或配置时交回整合者串行处理。
- 交付前，该 worktree 的写入须**全部结束或已协调暂停**，再固定交付批次快照。
- review、修复、验证及 Git 交付期间不得恢复该 worktree 的并发写入；收口后再恢复写入和补派。

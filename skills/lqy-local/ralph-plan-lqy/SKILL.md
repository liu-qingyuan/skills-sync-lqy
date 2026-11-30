---
name: ralph-plan-lqy
disable-model-invocation: true
description: "规划或启动 Open Ralph GitHub issue backlog：worker 与启动命令按项目 `docs/agents/agent-runtime.md`（Codex、Pi 或 Claude Code）。Use for `$ralph-plan`, `$ralph`, AFK coding loops, or clearing GitHub issue backlogs."
---

# Ralph Plan

仅在用户明确调用或要求启动循环时使用；“以 Ralph 为标准”或更新技能不表示启动授权。worker、启动命令和嵌套保护以项目 `docs/agents/agent-runtime.md` 的 `## Ralph worker` 为准。本 skill 只负责启动策略；每轮的选票、gate、实现交接和完成条件以 `templates/issue-backlog-prompt.md` 为准。

## 边界

- 直接调用即启动；明确要求只规划或不运行时除外。
- runtime 文件声明的嵌套保护变量已设置时，当前进程已是 Ralph iteration；禁止再次启动。
- 只运行当前会话所在的 Git worktree。
- 使用 runtime 文件声明的 worker；用户明确指定其他 worker 时才改用，且不修改 runtime 文件。

## 执行

1. 读取 `docs/agents/agent-runtime.md`。缺失时停止并提示用户显式运行 `$setup-matt-pocock-skills-lqy`；不要猜测 worker 或命令。
2. 按其 `## Ralph worker` 启动，`<skills-root>` 取该文件声明的值；只追加用户要求的非默认参数。
3. 启动返回任何状态后都直接报告结果与日志，不要自动重试或换 worker。

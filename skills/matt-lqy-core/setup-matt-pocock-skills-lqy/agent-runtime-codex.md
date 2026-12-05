# Agent runtime

本仓库的 agent runtime：**Codex**。由 `$setup-matt-pocock-skills-lqy` 生成；切换 runtime 时让 agent 按该 skill 对应的 `agent-runtime-*.md` 模板重写本文件，skills 本身不改。

## Skills 根目录

`<skills-root>`：`{{skills-root}}`

## 项目指令

根目录 `AGENTS.md` 是唯一项目指令来源。

## Ralph worker

当前进程不是 Ralph worker 时，在 repo 根目录运行：

```bash
cd <repo-root>
python3 <skills-root>/ralph-plan-lqy/scripts/run_locked_ralph.py \
  --worktree . \
  -- \
  env RALPH_PLAN_WORKER=1 \
  ralph \
    --agent codex \
    --completion-promise "<ralph-finished-no-ready-issues/>" \
    --max-iterations 20 \
    --no-commit \
    --no-questions \
    --prompt-file <skills-root>/ralph-plan-lqy/templates/issue-backlog-prompt.md
```

- 嵌套保护：`RALPH_PLAN_WORKER=1` 表示当前进程已是 Ralph iteration。
- 依赖：`ralph`（Open Ralph，需要 Bun）和 `codex` CLI。
- runner 负责 worktree lock；不要再套其他 runner。
- Windows（PowerShell）：用 `python` 代替 `python3`；没有 `env`，先 `$env:RALPH_PLAN_WORKER = "1"`，结束后 `Remove-Item Env:RALPH_PLAN_WORKER`；续行符 `\` 换成反引号或写成一行。提示词经命令行参数传给 worker，`codex` 需是原生 `.exe`；npm 的 `codex.cmd` 经 cmd.exe 转发多行参数可能被截断。
- 权限：Ralph 默认 `--allow-all`，Codex worker 因此以 `--dangerously-bypass-approvals-and-sandbox` 运行（跳过审批且不启用 Codex 沙箱）。这不提供额外隔离，只在可信 worktree 中运行。

## Review

- Broad Review：使用当前会话的子 agent 能力并行启动只读 reviewer，记录 agent IDs；不猜工具参数。
- Focused Closure：继续原 reviewer。

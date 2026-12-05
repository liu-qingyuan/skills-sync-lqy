# Agent runtime

本仓库的 agent runtime：**Pi**。由 `$setup-matt-pocock-skills-lqy` 生成；切换 runtime 时让 agent 按该 skill 对应的 `agent-runtime-*.md` 模板重写本文件，skills 本身不改。

## Skills 根目录

`<skills-root>`：`{{skills-root}}`

## 项目指令

根目录 `AGENTS.md` 是唯一项目指令来源。

## Ralph worker

有 Pi 会话的 `run_ralph` 工具时直接调用，并只传用户要求的非默认参数。模板不在工具默认路径时，传入实际 `promptFile`。

`run_ralph` 已负责 Pi agent、project trust、`--no-commit`、`--no-questions`、worktree lock 和完整日志。不要再套 runner。工具返回任何状态后都直接报告结果与 `full_log`，不要自动启动 CLI 重试。

仅当 `run_ralph` 不可用且当前进程不是 Ralph worker 时，回退 locked CLI：

```bash
cd <repo-root>
python3 <skills-root>/ralph-plan-lqy/scripts/run_locked_ralph.py \
  --worktree . \
  -- \
  ralph \
    --agent pi \
    --completion-promise "<ralph-finished-no-ready-issues/>" \
    --max-iterations 20 \
    --last-activity-timeout 15m \
    --no-commit \
    --no-questions \
    --prompt-file <skills-root>/ralph-plan-lqy/templates/issue-backlog-prompt.md \
    -- \
    --approve
```

- 嵌套保护：`PI_RUN_RALPH_WORKER=1` 表示当前进程已是 Ralph iteration。
- `--approve` 只批准本轮加载可信 worktree 的项目资源，不提供 sandbox。
- Windows（PowerShell）：用 `python` 代替 `python3`；续行符 `\` 换成反引号或写成一行。提示词经命令行参数传给 worker，`pi` 需是原生 `.exe`；npm 的 `pi.cmd` 经 cmd.exe 转发多行参数可能被截断。

## Review

- Broad Review：并行启动只读 reviewer，记录 agent IDs。
- Focused Closure：resume 同一 IDs。

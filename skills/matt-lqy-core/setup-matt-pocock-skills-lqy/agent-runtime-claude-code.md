# Agent runtime

本仓库的 agent runtime：**Claude Code**。由 `$setup-matt-pocock-skills-lqy` 生成；切换 runtime 时让 agent 按该 skill 对应的 `agent-runtime-*.md` 模板重写本文件，skills 本身不改。

## Skills 根目录

`<skills-root>`：`{{skills-root}}`

## 项目指令

根目录 `AGENTS.md` 是唯一项目指令来源。Claude Code 读取 `CLAUDE.md`，因此本地 `CLAUDE.md` 必须包含一行 `@AGENTS.md`；不要把规则复制进 `CLAUDE.md`。

## Ralph worker

当前进程不是 Ralph worker 时，在 repo 根目录运行：

```bash
cd <repo-root>
python3 <skills-root>/ralph-plan-lqy/scripts/run_locked_ralph.py \
  --worktree . \
  -- \
  env RALPH_PLAN_WORKER=1 \
    RALPH_CLAUDE_BINARY=<skills-root>/ralph-plan-lqy/scripts/claude_stream_worker.py \
  ralph \
    --agent claude-code \
    --completion-promise "<ralph-finished-no-ready-issues/>" \
    --max-iterations 20 \
    --no-commit \
    --no-questions \
    --prompt-file <skills-root>/ralph-plan-lqy/templates/issue-backlog-prompt.md
```

- 嵌套保护：`RALPH_PLAN_WORKER=1` 表示当前进程已是 Ralph iteration。
- 依赖：`ralph`（Open Ralph，需要 Bun）和 `claude` CLI。
- 结束信号：Open Ralph 只比较 worker 原始输出的最后一行，流式输出时那一行是 JSON 记录；`RALPH_CLAUDE_BINARY` 指向的 `claude_stream_worker.py` 原样转发流并在末尾补上最终回答的最后一行。去掉它，没有可领 Ticket 时循环会空转到 `--max-iterations`。
- runner 负责 worktree lock；不要再套其他 runner。
- 权限：Ralph 默认 `--allow-all`，Claude Code worker 因此以 `--dangerously-skip-permissions` 运行；无人值守循环无法回答权限提示。这不提供 sandbox，只在可信 worktree 中运行。
- Windows（PowerShell）：用 `python` 代替 `python3`；没有 `env`，先 `$env:RALPH_PLAN_WORKER = "1"`，结束后 `Remove-Item Env:RALPH_PLAN_WORKER`；续行符 `\` 换成反引号或写成一行。Windows 不能把 `.py` 当 worker 可执行文件，因此去掉 `RALPH_CLAUDE_BINARY`，给 `ralph` 加 `--no-stream`：缓冲输出后最后一行就是最终回答。提示词经命令行参数传给 worker，`claude` 需是原生 `claude.exe`；npm 的 `claude.cmd` 经 cmd.exe 转发多行参数可能被截断。

## Review

- Broad Review：每个 reviewer 使用 `lqy-reviewer` subagent（`.claude/agents/lqy-reviewer.md`：只读，禁用 `Agent` 和 GitNexus MCP），并行启动并记录 agent IDs。
- Focused Closure：用 `SendMessage` 继续原 reviewer。
- `lqy-reviewer` 缺失（例如新 clone）时：从已安装 `setup-matt-pocock-skills-lqy` 的 `templates/claude-code-reviewer.md` 补写该文件；新定义下次会话生效，本次改用通用 subagent，并在派发提示中写明只读和禁用项。

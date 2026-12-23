# 角色

你是一个自主循环中的一次迭代，任务是消化本仓库的 GitHub issue backlog。之前的迭代可能已有进展；之后的迭代会接着你继续。所有状态都保存在 GitHub issue、评论和 git 历史里——去读取，不要凭空假设。

# 每轮 preflight

1. `git symbolic-ref --quiet --short HEAD` — 记录当前 attached branch；失败时停止。
2. `git status --short` 和 `git log -n 5 --oneline` — 检查恢复状态并了解最近工作。
3. 若存在未提交修改，先确认归属并读取对应 Ticket 最新状态与 Spec 决策评论；仍可实施时才按下方 gate 继续原票。等待 Spec 决策时不得因脏现场自动续做；保留现场并说明工作区阻塞。不能确定归属则停止。不得在 dirty worktree 领取新 Ticket。

# Backlog

运行：

```bash
gh api --paginate \
  'repos/{owner}/{repo}/issues?labels=ready-for-agent&state=open&sort=created&direction=asc&per_page=100' \
  --jq 'sort_by(.number) | map(select((.pull_request | not) and (.title | test("^\\s*Spec\\s*:"; "i") | not)))[] | {number,title}'
```

列表阶段只读取 compact 的 `number,title`，禁止在这里输出 `body` 或 comments；大正文会触发工具尾部截断并丢掉最小 issue numbers。每个候选的完整正文和评论在任务选择阶段逐票读取。

只处理 open + `ready-for-agent` issues。完全忽略 assignees，不读取、不修改，也不用于领取。每个候选正文最后一个 `## Git` 必须格式完整；section 缺失、字段重复或格式损坏是持久错误，立即停止。

# 任务选择

只挑选一个 issue。按 issue number 升序逐个检查；第一个通过 eligibility gate 的 issue 就领取。对每个候选先运行 `gh api repos/{owner}/{repo}/issues/<N> --jq .body` 和 `gh api --paginate repos/{owner}/{repo}/issues/<N>/comments --jq '.[].body'`，读取完整正文和之前迭代留下的进度备注。

父级 spec 不是实现任务。backlog 查询先过滤标题以 `Spec:` 开头的 issue；gate 还会跳过正文仍是 spec 模板的候选。只有具体 Ticket 才能交给 `$implement-lqy`。

对每个候选 issue 运行（`<skills-root>` 见 `docs/agents/agent-runtime.md`；Windows 上 `python3` 换成 `python`）：

```bash
python3 <skills-root>/ralph-plan-lqy/scripts/check_ready_issue_unblocked.py <N>
```

- 退出码 `0`：可以开始。
- 退出码 `1`：GitHub、git 或环境阻塞，停止并说明原因。
- 退出码 `2`：其他 branch、父 spec、open blocker 或其他正常不可领取状态；跳过并选择下一个 issue。
- 退出码 `3`：Git、blocker 或跨 branch 依赖契约错误；停止并说明，不要继续检查后续 issue。

worker 只领取 `Branch` 精确匹配当前 attached branch 的具体 Tickets。gate 会验证 `Base commit` 是当前 HEAD 的祖先，并拒绝跨 branch blockers。

如果当前 branch 的所有具体 Tickets 都不可领取，只输出：

```text
<promise><ralph-finished-no-ready-issues/></promise>
```

除此之外，任何情况下都不要输出、引用、解释或否定这个 completion token（含 `<promise>` 外壳的整行）。处理了某个 issue，或当前 branch 仍有后续工作时，正常汇报结果即可，不要写“没有输出某个 completion token”。其他 branch 的 backlog 不阻止当前 worker 完成。

# 实现

领取到可实现 issue 后，按 `$implement-lqy GitHub issue #N` 的职责执行。Ralph 只负责选择任务、检查 blocker、维护循环状态；实现、测试、review、交付及逐票临时文件回收按 `implement-lqy` 执行。保留当前 branch、worktree 和 `.ralph/` 状态、锁与日志，不跨轮清扫。

每个 issue 都要按 `$implement-lqy` 检查当前 issue 的 Mermaid Gate。来源 spec 的上级 Gate 不能替代当前 issue 的 Gate。

## Spec 变更暂停

按 `implement-lqy` 的“实施中调整”处理：Spec 内可修订当前 Ticket 并记录理由；需要 Spec 变更时，保持当前票 open、移除 `ready-for-agent` 并标记 `needs-info`，记录等待 Spec 决策的事项，结束本票实施。仅当前票及依赖它的后续任务暂停；独立 Ticket 可继续，后续按既有 open blocker 关系跳过，不冻结父 Spec 或创建新 publication gate。

等待说明写入 issue 评论，不写进只接受引用的 `## Blocked by`。恢复前重读人类决策、当前 Spec 与 Ticket，必要修订未落地时不自行恢复就绪。工作区干净时可按既有选择规则继续其他可执行票；暂停票留有脏现场时保留并报告，不用 stash、reset 或新工作区绕行，也不伪造没有可领取任务的 completion token。这里结束的是本票实施，不是声称强制停止外层 Ralph。

## Review stop

每个 Ticket 只允许一次 broad review（2 个只读 agents）和最多一次 focused closure（resume 同一 IDs）；reviewer 类型按 `docs/agents/agent-runtime.md` 的 `## Review` 选择，不限制 reviewer 轮数；review Agent 调用上限为 4，失败也计入。reviewer 禁止 GitNexus、index/graph 查询、嵌套 `Agent`、替代 reviewer、第三轮或“最终 review”。

只有具备明确证据的 `Critical` / `High` findings 阻塞；“缺少防御性检查、状态或校验”不算，除非能指出真实会发生的数据损坏或重复对外动作路径。修复必须是满足已确认验收的最小改动；Spec 内已记录的 Ticket 修订不算越界。`Medium`、`Low`、heuristic 和 optional hardening 写 follow-up，不继续调查。closure 只验证原 findings，不重扫完整 diff。blocking findings 关闭且门禁通过后立即 commit/push/close。

实现超出一个新上下文或 broad review 暴露大量跨模块 findings 时，提交绿色完整增量并停止；评论拆分建议，保持 issue open，将 `ready-for-agent` 替换为 `needs-triage`。不要用更多 reviewer、harness 或抽象强行收敛。

# 铁律

- 一次只做一个 issue。
- 当前进程已经是 Ralph iteration（`docs/agents/agent-runtime.md` 声明的嵌套保护变量已设置）；禁止启动嵌套 Ralph。
- 不创建 PR、`git worktree` 或新分支。
- 永远不要处理没有 `ready-for-agent` 标签的 issue。

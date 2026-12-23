---
name: implement-spec-subagent-lqy
description: 使用子 agent 安全并行实施已授权 Spec；开始前由用户选择工作区模式，由单一整合者验证交付。Ralph 仍是默认入口。
disable-model-invocation: true
---

# 子 agent 实施 Spec

用户授权并行实施该 Spec 后运行，也可由承接授权的主流程派发，无需逐票重复请求授权。优先从当前对话确定已批准的 Spec；不能唯一确定时才询问 issue 编号或 URL。规划确认或发布 Tickets 不是实施授权，不与其它实施流程消费同一批任务或嵌套启动另一调度器。缺少 Spec/Tickets 或 tracker 配置时提示对应前置 skill，然后停止。

## 并行

使用当前会话实际可用的子 agent 能力，按其工具约定并行派发独立任务、收取结果；不预设平台、工具名或调用参数，不逐票派发后立即等待。每个 Ticket 派一个新的实施 agent，使用全新上下文，不继承主对话；通过 Spec、Ticket、研究记录和 commit 指针提供背景。需要另派收尾修复时也使用新的实施 agent 与全新上下文，不因此新增修复或 review 阶段。

主线程是唯一整合者。worker 可在本票范围内委派只读查证，不再拆派实施、不扩大范围、不绕过 review 预算。正式 review 与最终交付由整合者负责。

## 工作区模式

首次派发前用一个问题让用户选择；用户已指明时直接采用。推荐符合项目约定的选项，说明交付后默认回收本次临时 worktree，可要求保留。创建时记录路径、分支及所属 Ticket 或 Spec。

1. **自动（当前分支）**：在当前 worktree 整合。整合者按 Ticket 决定 worker 共享该 worktree 或使用独立 worktree：明确不相交的小任务优先共享；需要独立提交或滚动整合时用独立 worktree。
2. **自动（新分支）**：整合者从 `## Git` 目标新建工作分支和独立 worktree，在其中整合，用户当前 checkout 不动；其余同模式 1。交付仍推到 `## Git` 目标。
3. **全部独立 worktree**：每个 worker 在自己新建的 worktree 和分支上实施，不共享写入。

任一模式都先核查实际写入文件与测试/构建/服务资源，不假设派发自动隔离，也不靠 worktree 消除共享契约或数据冲突；无法安全并行的部分串行。有 worker 共享 worktree 时，读取并执行 [SHARED-WORKTREE.md](SHARED-WORKTREE.md)。

## 实施中调整

worker 可按 `implement-lqy` 的“实施中调整”补充或修订当前 Ticket 正文与评论，不需重新请求人类批准；分工和共享写入变化由整合者协调，标签、push 与关闭仍由整合者负责。

收到需要 Spec 变更的报告时立即暂停当前票及依赖它的后续任务：不再派发这些后续票，已在运行的受影响 worker 协调暂停并保留现场；新查明的真实依赖由整合者同步到对应 Ticket，不制造依赖。独立 Ticket 可继续，不等待整份 Spec 或整批结果。整合者只将当前票保持 open、移出 `ready-for-agent` 并标记 `needs-info`，不更改父 Spec 的需求或全局就绪状态；依赖票由既有 open blocker 关系阻塞。人类决策、必要 Spec 修订与 Ticket 对齐后，才按现有授权和新上下文派发规则恢复；交付仍遵守原有快照与工作区约束。

## 执行

1. 完整读取 Spec 与关联 Tickets。`## Git` 仍是最终集成目标，父子三字段必须一致；临时工作分支不改合同。开始前确认集成 worktree 干净、有正确 upstream，且该批任务只有一个整合者；不能确认则先协调。

2. 在集成 worktree 运行已安装 `ralph-plan-lqy` 的 `scripts/check_ready_issue_unblocked.py <N>`，只派发本 Spec 的 open + `ready-for-agent` 具体 Ticket：`0` 可派发，`2` 跳过，`1/3` 停止。不使用 assignee 领取，不绕过 publication gate；结合真实依赖和资源风险选择安全 frontier。

3. 派发时给出 Ticket/Spec 指针、实际工作区、写入范围、已验证起点与项目规则。worker 读取并执行 `implement-lqy` 的**受委派 worker**纪律：一票实现、TDD/聚焦验证并交回证据。独立 worktree 可本地 commit，不 push、不改标签或关闭 issue；允许上述当前 Ticket 正文与评论修订。

4. 收完整结果并核对真实变更：Ticket、实际文件、临时资源记录、验证命令/结果、阻塞状态；独立提交还须核对分支、起点与 commit SHA。失败或 Oversized 保留现场与未完成状态，不盲目重复派发或扩建。整合者明确本次交付的 Tickets/文件，并记录 review fixed point；其它工作不混入本批次。

5. 独立 worktree 的候选由整合者**串行合并**，然后固定交付批次快照。先运行相关完整测试/构建，读取已安装 `implement-lqy` 的 [DELIVERY.md](../implement-lqy/DELIVERY.md)，此时只执行其中的“Feature 当前事实”，由整合者处理默认首次启用；新增记录与门禁资产纳入本批次并重新固定快照。再在同一快照上读取并执行 `code-review-lqy`、Feature 门禁和验收；保留其双轴预算与停止规则。冲突、范围不明或门禁失败时停止交付，不 reset/rebase/force-push。

6. 通过后由整合者 commit/push、评论证据并关闭对应 Tickets；未验证或未 push 不能释放依赖。逐票关闭已完成的子 agent 会话，执行 `DELIVERY.md` 的“回收临时资源”，再刷新 frontier 补空闲名额；独立 worktree 不等待整批。全部 Tickets 交付并通过 Spec 整体验收才关闭父 Spec；仍有 open Tickets 而无可执行前沿时报告阻塞，不另启无预算的最终 review。

## 收口

模式 2 的临时整合 worktree 跨票保留；父 Spec 关闭后，记下最终 HEAD，回到原工作区再按同一规则回收。报告工作区模式、目标分支/HEAD、已交付与剩余 Tickets、验证、回收及保留现场。恢复前核对 agents、Git 与 issue 证据，不重复派发仍在运行的票。本 skill 是执行约定，不提供调度服务或运行时锁。

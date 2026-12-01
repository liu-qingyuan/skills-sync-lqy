---
name: implement-lqy
description: "实现一个指定或已授权派发的 Ticket，遵循公开 Seam 的 TDD、预算化双轴 review 和单上下文停止规则。"
---

实施用户指定或已获用户授权的实施流程派发的一个 Ticket。收到编号或 URL 时，先按 tracker 契约获取完整正文、标签和评论，并说明标题；引用有歧义就询问。父 spec 仍需拆分时，提示用户先运行 `$to-tickets-lqy` 或指定子 Ticket，不自动发布或启动循环。

实现前满足当前 Ticket 的 `$mermaid-gate-lqy`。Ticket 改变 Module、Interface、Seam 或知识归属时，先使用 `$codebase-design-lqy`；否则不要为了流程加载完整设计审查。尽可能在商定接缝处读取并执行 `tdd-lqy` 的 `SKILL.md`；沿用 spec 中已确认的 Seam，只有真实歧义才询问。实现中运行聚焦测试，完成后运行相关完整测试套件；同 worktree 并行时，worker 只跑互不干扰的聚焦测试，完整套件与共享构建由整合者统一执行。

## 实施中调整

有关联父 Spec 时，先读取完整正文和相关决策评论，以其目标、范围、Contract、验收和已确认取舍为上位依据。按承诺是否改变判断影响，不以“没有编辑 Spec 文字”为准；无父 Spec 时沿用用户已授权范围，不补造 Spec。

- **Spec 不变**：可自行补充或修订当前 Ticket 的说明、实施计划和验收细化，在对应 issue 简记事实与调整理由，然后继续；无需重复请求人类批准。不能削弱父 Spec 的承诺或改变冻结的 Git 契约。
- **需要 Spec 变更**：暂停当前 Ticket 及依赖它的后续任务，保留现场和未完成状态，记录不一致、影响及待决点；不自行修改父 Spec，也不靠改 Ticket 绕过它。同一 Spec 的独立 Ticket 可继续，不冻结整份 Spec。
- **记录暂停**：由单票交付者或整合者保持当前 issue open，移除 `ready-for-agent` 并标记已有 `needs-info`。后续依赖沿用 open blocker 关系，不批量修改独立票的状态，不新增标签或 publication gate。受委派 worker 立即通知整合者处理暂停状态与后续依赖。
- **恢复**：人类决策明确、需要的 Spec 修订落地且当前 Ticket 已对齐后，重读当前 Spec、Ticket 和决策评论，再恢复就绪与原已授权实施；不能只靠改 Ticket 或恢复标签替代 Spec 决策。重新派发仍使用新的实施 agent，不自动启动新循环。

## Feature 当前事实

Feature 门禁默认开启。读取已安装 setup skill 的 `feature-docs.md`，并核对项目 `docs/agents/feature-docs.md`（若有）的补充约定和明确关闭决定；缺失时从模板创建。旧版仅写“未启用”不阻止默认流程，不要求授权标记或先运行 setup：

- 项目明确关闭时遵守原决定；否则，有 `.feature-docs/run` 时维护本任务相关能力，不替代测试或双轴 review。
- 尚未启用且已有真实能力及通过的业务测试时，由单票交付者或整合者在进入双轴 review 前按该文档完成首次启用，记录和门禁资产纳入本次 review 与交付，不重跑完整 setup。
- 尚无真实能力或测试未通过时暂缓，不提前安装；条件具备后的交付直接接续，不再请求激活。

同 worktree 并行须先指定单一整合者与不相交的写入文件；worker 只交回本票文件、就绪状态和验证证据，不安装 hooks、改共享配置或执行下方 Git/issue 交付，由整合者执行。

## 受委派 worker

主流程已获实施授权、明确派发本票并约定由整合者收口时，核对任务、工作区和写入范围，按 TDD 实现并聚焦验证。可在本票范围内委派只读查证，不再拆派实施、不扩大范围、不绕过 review 预算。

可按“实施中调整”更新当前 Ticket 正文与评论；改变既定写入分工或共享资源使用时先由整合者协调。共享工作区不操作 Git/index，交回实际文件与证据；独立 worktree 的私有分支仅本地 commit，另交回起点与 commit SHA，不要求 remote upstream。Review、push 与 issue 收口由整合者执行，此合同覆盖下方对应交付步骤。过大或失败交回现场与未完成状态，不自行改标签或关闭 issue。单票直用及未另设整合者的 Ralph worker 保持原流程。

## Review

完成验证后，按 skills 列表中的实际路径读取并完整执行 `$code-review-lqy` 的 `SKILL.md`；不假设存在 `Skill` tool。fixed point、双轴 reviewer、blocking 标准、focused closure、调用预算和停止规则均以该 skill 为唯一来源；review 与门禁通过后继续完成 Ticket。

## Oversized Stop

若实现已超出一个新上下文，或 broad review 暴露大量跨模块 findings，停止扩建。提交一个行为完整、测试通过的增量，记录剩余拆分并保持 issue open；不要增加 harness、抽象或 reviewer 来强行收敛。

遵守 `docs/agents/issue-tracker.md` 的语言约定。多行 `gh issue comment` 使用 heredoc 或 `--body-file`。

- 完成：启用记录门禁的项目先通过 `check --staged`，commit 后通过 `check --ref HEAD`；然后 push，评论 hash、验证结果和摘要，关闭 issue。
- Oversized 或有完整增量：同步当前能力与剩余；通过已启用的记录门禁后 commit/push，评论已完成内容和拆分建议，不关闭 issue。
- 没有 upstream：停止并要求用户确认，不要创建远程分支。

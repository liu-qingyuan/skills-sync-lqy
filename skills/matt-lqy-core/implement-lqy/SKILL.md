---
name: implement-lqy
description: "实现一个指定或已授权派发的 Ticket，遵循公开 Seam 的 TDD、预算化双轴 review 和单上下文停止规则。"
---

实施用户指定或已获用户授权的实施流程派发的一个 Ticket。收到编号或 URL 时，先按 tracker 契约获取完整正文、标签和评论，并说明标题；引用有歧义就询问。父 spec 仍需拆分时，提示用户先运行 `$to-tickets-lqy` 或指定子 Ticket，不自动发布或启动循环。

实现前满足当前 Ticket 的 `$mermaid-gate-lqy`。Ticket 改变 Module、Interface、Seam 或知识归属时，先使用 `$codebase-design-lqy`；否则不要为了流程加载完整设计审查。尽可能在商定接缝处读取并执行 `tdd-lqy` 的 `SKILL.md`；沿用 spec 中已确认的 Seam，只有真实歧义才询问。实现中运行聚焦测试，完成后运行相关完整测试套件；同 worktree 并行时，worker 只跑互不干扰的聚焦测试，完整套件与共享构建由整合者统一执行。

默认复用指定工作区，查证、测试或 review 不额外创建 worktree。临时脚本、草稿等放在仓库外的本票专用临时目录；创建时记下路径和用途，临时 worktree 另记所属 Ticket 和分支。无需另建清单文件。

## 不写防御性代码

只实现 Ticket 要求的用户可见行为。不为假想场景加 guard、fallback、`try/except`、token/版本校验或“未验证 / unknown”状态；只在系统边界（用户输入、外部 API）校验，内部代码和框架保证直接信任，错误直接抛出或明确呈现。原因：防御代码是副作用，会增加维护面、掩盖真实错误，并让项目停在“技术完成、真站没跑”。验证状态写在交付评论里，不写进代码、README 或产品状态。

## 实施中调整

有关联父 Spec 时，先读取完整正文和相关决策评论，以其目标、范围、Contract、验收和已确认取舍为上位依据。按承诺是否改变判断影响，不以“没有编辑 Spec 文字”为准；无父 Spec 时沿用用户已授权范围，不补造 Spec。

- **Spec 不变**：可自行补充或修订当前 Ticket 的说明、实施计划和验收细化，在对应 issue 简记事实与调整理由，然后继续；无需重复请求人类批准。不能削弱父 Spec 的承诺或改变冻结的 Git 契约。
- **需要 Spec 变更**：暂停当前 Ticket 及依赖它的后续任务，保留现场和未完成状态，记录不一致、影响及待决点；不自行修改父 Spec，也不靠改 Ticket 绕过它。同一 Spec 的独立 Ticket 可继续，不冻结整份 Spec。
- **记录暂停**：由单票交付者或整合者保持当前 issue open，移除 `ready-for-agent` 并标记已有 `needs-info`。后续依赖沿用 open blocker 关系，不批量修改独立票的状态，不新增标签或 publication gate。受委派 worker 立即通知整合者处理暂停状态与后续依赖。
- **恢复**：人类决策明确、需要的 Spec 修订落地且当前 Ticket 已对齐后，重读当前 Spec、Ticket 和决策评论，再恢复就绪与原已授权实施；不能只靠改 Ticket 或恢复标签替代 Spec 决策。重新派发仍使用新的实施 agent，不自动启动新循环。

## 受委派 worker

同 worktree 并行须先指定单一整合者与不相交的写入文件。只有整合者可安装 hooks、改共享配置或执行最终 Git/issue 交付。

主流程已获实施授权、明确派发本票并约定由整合者收口时，核对任务、工作区和写入范围，按 TDD 实现并聚焦验证。可在本票范围内委派只读查证，不再拆派实施、不扩大范围、不绕过 review 预算。

可按“实施中调整”更新当前 Ticket 正文与评论；改变既定写入分工或共享资源使用时先由整合者协调。共享工作区不操作 Git/index，交回实际文件与证据；独立 worktree 的私有分支仅本地 commit，另交回起点与 commit SHA，不要求 remote upstream。Review、push 与 issue 收口由整合者执行，此合同覆盖 `DELIVERY.md` 中的对应交付步骤。过大或失败交回现场与未完成状态，不自行改标签或关闭 issue。单票直用及未另设整合者的 Ralph worker 属于交付者，按下节完成 review 与交付。

## 按角色交付

- **受委派 worker**：交回本票文件、就绪状态、聚焦验证证据和临时资源记录；不自行回收工作区或执行最终交付，不必读取 `DELIVERY.md`。
- **单票交付者或整合者**：完成相关完整测试后、进入正式 review 前，必须读取并执行 [DELIVERY.md](DELIVERY.md)，处理 Feature 当前事实、双轴 review、Git/issue 收口及交付后的临时资源回收。首次启用产生的记录与门禁资产须在 review 前纳入交付快照。

Oversized 有完整绿色增量需要交付时，由交付者读取同一文件。

## Oversized Stop

若实现已超出一个新上下文，或 broad review 暴露大量跨模块 findings，停止扩建。提交一个行为完整、测试通过的增量，记录剩余拆分并保持 issue open；不要增加 harness、抽象或 reviewer 来强行收敛。

遵守 `docs/agents/issue-tracker.md` 的语言约定。多行评论优先用 heredoc 配 `gh api repos/{owner}/{repo}/issues/<N>/comments -F body=@-`。

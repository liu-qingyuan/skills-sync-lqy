# Review 与交付

仅由单票交付者或整合者在相关完整测试完成后、进入正式 review 前读取并执行；Oversized 有完整绿色增量需要交付时也按此收口。受委派 worker 按 `SKILL.md` 交回结果，不执行最终交付。

## Feature 当前事实

Feature 门禁默认开启。读取已安装 setup skill 的 `feature-docs.md`，并核对项目 `docs/agents/feature-docs.md`（若有）的补充约定和明确关闭决定；缺失时从模板创建。旧版仅写“未启用”不阻止默认流程，不要求授权标记或先运行 setup：

- 项目明确关闭时遵守原决定；否则，有 `.feature-docs/run` 时维护本任务相关能力，不替代测试或双轴 review。
- 尚未启用且已有真实能力及通过的业务测试时，由单票交付者或整合者在进入双轴 review 前按该文档完成首次启用，记录和门禁资产纳入本次 review 与交付，不重跑完整 setup。
- 尚无真实能力或测试未通过时暂缓，不提前安装；条件具备后的交付直接接续，不再请求激活。

## Review

完成验证后，按 skills 列表中的实际路径读取并完整执行 `$code-review-lqy` 的 `SKILL.md`；不假设存在 `Skill` tool。fixed point、双轴 reviewer、blocking 标准、focused closure、调用预算和停止规则均以该 skill 为唯一来源；review 与门禁通过后继续完成 Ticket。

## Git 与 issue 交付

- 完成：启用记录门禁的项目先通过 `check --staged`，commit 后通过 `check --ref HEAD`；然后 push，评论 hash、验证结果和摘要，关闭 issue。
- Oversized 或有完整增量：同步当前能力与剩余；通过已启用的记录门禁后 commit/push，评论已完成内容和拆分建议，不关闭 issue。
- 没有 upstream：停止并要求用户确认，不要创建远程分支。

## 回收临时资源

每票验证通过、push 成功并确认 issue 已关闭后，由交付者按创建记录立即回收，不等整批，不再跑代码 `$clean`。暂停、失败、Oversized 或用户要求保留时，保留现场。只处理本次新建、归属明确、已无人使用的临时资源：

- 按确切路径删除不再需要的临时文件，再移除空目录。保留交付物、验证证据和恢复资料，不按名称或目录批量清扫。
- 临时 worktree：等相关 agent 和进程退出，从外部用 `git worktree list --porcelain` 核对路径、分支、交回的 HEAD 和未锁定状态。确认 `git merge-base --is-ancestor <HEAD-SHA> <目标已推送SHA>` 成功，且 `git -C <path> status --porcelain --untracked-files=all --ignored` 成功且无输出，才用 `git worktree remove -- <path>`，再回查列表。保留原有、共享在用、`## Git` 目标和 Ralph 工作区，不删分支。

报告回收结果，跳过或失败时列出保留路径和原因；不强删、不用 `git clean`、不回滚交付。

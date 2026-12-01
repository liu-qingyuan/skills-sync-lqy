# Review 与交付

仅由单票交付者或整合者在相关完整测试完成后、进入正式 review 前读取并执行；Oversized 有完整绿色增量需要交付时也按此收口。受委派 worker 沿用 `SKILL.md` 的写入与 Git 权限，只交回就绪状态和证据，不执行最终交付。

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

---
{
  "paths": [
    "skills/matt-lqy-core/implement-lqy/**",
    "skills/matt-lqy-core/implement-spec-subagent-lqy/**",
    "skills/matt-lqy-core/code-review-lqy/**",
    "skills/matt-lqy-core/to-spec-lqy/**",
    "skills/matt-lqy-core/to-tickets-lqy/**",
    "skills/matt-lqy-core/ask-matt-lqy/**",
    "docs/architecture/spec-implementation.md",
    "scripts/tests/test_skill_maintenance.py",
    "skills/lqy-local/ralph-plan-lqy/scripts/producer_adapter.py",
    "skills/lqy-local/ralph-plan-lqy/tests/test_producer_adapter.py",
    "skills/lqy-local/ralph-plan-lqy/templates/issue-backlog-prompt.md",
    "skills/lqy-local/ralph-plan-lqy/tests/test_eligibility_gate.py"
  ],
  "fingerprint": "sha256:83d8ef166ff26b1a305df2d343f4d2568572e234df02453cbd2026a0f51feb39"
}
---

# Ticket 实施与交付

## 当前行为

Spec 与 Tickets 以最小充分为准，不按篇幅、故事数或技术层扩写拆票。Spec 记录关键业务假设及其验证样本类型，尚未真实跑过的部分只在 Further Notes 末尾写一行；Ticket 引用相关约束，只覆盖目标涉及的层和真正需要的 prefactor，验收只写用户可见结果，不复制验证状态。验证状态不建模成产品状态、校验或文案；不强制每票真实采样或上线，不新增 section 或 publisher 字段。implement 与 tdd 不写只服务假想场景的 guard、fallback、宽泛 catch、静默默认值或“未验证/unknown”状态，只在系统边界校验；code-review 的 Spec finding 只针对用户可见行为，缺少防御性检查不构成 Critical/High，除非能指出真实的数据损坏或重复对外动作路径。第一版优先以最简单方案跑通已确认核心路径；安全、鉴权、审核等新增要求须由用户提出或经询问确认，未确认不进入方案、Ticket 或验收。Spec/Ticket 的设计审查只核对已确认范围，不把未确认要求包装成必要 prefactor 或 blocker。真正使当前目标成立的必要条件应在最初相关讨论中说明具体依据；后续才发现则回到讨论，不自行加入或静默省略关键缺口。

Spec 与 Ticket 的常规任务包含发布，写作、范围、批准、Git 契约、发布与恢复规则均留在各自 `SKILL.md`，不额外跳转必经发布文档。实施按角色区分：主入口保留 Spec/Ticket 权限、暂停/恢复、worker 写入限制和过大停止；受委派 worker 交回本票文件、就绪状态、聚焦证据和临时资源记录，不负责最终交付，不必读取交付细则。单票直用、未另设整合者的 Ralph worker 及整合者属于交付者，在正式 review 前读取 `implement-lqy/DELIVERY.md`；并行入口复用其中的 Feature 和临时资源回收章节，不重复交付。主入口名称、调用 metadata、模板和 publisher 协议不变；不新增 skill 或运行时层。加载结构见[架构说明](../architecture/skill-loading.md)。

临时草稿放在仓库外，发布成功且 publication gate 关闭后回收。每票验证、push、关闭后由交付者按创建记录回收本票临时文件和已闲置的临时 worktree；后者须身份匹配、未锁定、已合入推送目标，且无修改、未跟踪或忽略文件。模式 2 临时整合 worktree 等父 Spec 关闭再处理。保留分支、既有工作区、契约目标、Ralph 状态和交付证据；未完成、归属不清或用户要求保留时留现场并报告。回收不重跑代码 `$clean`。

项目执行遵循 setup 记录的 `docs/agents/agent-runtime.md`，Ralph worker 与 review 绑定同一 runtime。reviewer 自身不设轮数限制，整个 review 仍最多调用四次 Agent。发布脚本从所安装 skill 的同级位置定位共享 producer adapter，保留显式路径覆盖与旧安装位置兼容。发布脚本与 adapter 在所有平台以 UTF-8 读写标准流和 `git`/`gh` 输出；Windows 上命令用 `python` 代替 `python3`。

实施者可在父 Spec 承诺不变时自行修订当前 Ticket 正文与评论、记录事实和理由，不需重新请求人类批准；父 Spec 仍是审查上位依据。需要 Spec 变更时，只暂停当前票及依赖它的后续任务：当前票保持 open、移出 `ready-for-agent` 并复用 `needs-info`，后续票由 open blocker 关系阻塞；同一 Spec 的独立票不冻结。人类决策与必要的 Spec 修订落地、当前 Ticket 对齐后重读再恢复原授权；整合者处理标签、暂停相关 worker 和恢复派发。

每个新 Ticket 派新的 worker 并使用全新上下文，只实施指定或已授权派发的一个 Ticket，沿用设计 gate、TDD、双轴 review。规划保留真实依赖并指出合理并行与资源冲突，发布后停止；Ralph 默认串行，可显式选择 implement-spec-subagent-lqy。新入口可由承接授权的主流程派发，首次派发前由用户选择工作区模式（自动当前分支、自动新分支、全部独立 worktree）；自动模式下安全独立的小任务可共享 worktree，独立提交/滚动整合用独立 worktree，共享规则在 `SHARED-WORKTREE.md` 中按需读取。worker 可在本票内做只读辅助；共享 worker 不操作 Git/index，独立 worker 可本地 commit。共享写入全部交回或暂停后，单一整合者对明确授权的单票/交付批次做有限双轴 review、完整验证及 Git/issue 收口后释放依赖；独立工作区可逐票滚动交付。记录门禁默认开启，尚未安装且未明确关闭时，在真实能力通过测试后由交付者在 review 前首次启用，新增记录与资产纳入同次交付；worker 仅交回就绪证据，不要求项目预先写授权标记。

Ticket publisher 的 Parent 展示父 issue 标题与引用，识别子 Tickets 时兼容旧编号格式，不以父标题是否改名判断归属；既有 ready 子 Ticket 仍冻结 Git 合同。整组 ready 状态回读成功后，先独立评论、成功后关闭 publication gate；评论失败时 gate 保持 open。共享 GitHub adapter 优先从 origin（无 origin 时用唯一 remote）绑定目标，首次创建前核对可达性和仓库名，现有 producer 的 issue/API 调用显式定位该目标；fork 的默认上游与 `GH_REPO` 不改变目标。核对失败、目标歧义或响应不符时在创建前停止。adapter、就绪检查与相关 skill 文档的 GitHub 操作统一用 `gh api` REST，不用 `gh issue/repo/label` 子命令（云端容器只放行 `gh api`）；REST 的 open/closed 转为 OPEN/CLOSED，列表排除 PR。

## 限制与剩余

这是执行约定，不是强制调度器或锁服务；已运行 worker 的暂停依赖协调与执行约定。暂停票留下脏现场时保留并报告，不能自动续做该票或强行换票；其他独立工作区不受影响，不宣称强制中止外层循环。实际文件、共享资源和稳定快照仍需核查，不按模块名推定独立；只读辅助不扩大范围、不绕过 review 预算，不与其它流程消费同一批票。明确关闭的项目沿用原决定，尚无真实能力或业务测试未通过时暂缓首次安装；集成分支无 upstream、冲突或门禁失败时停止，保留现场。文件合同/加载与 publisher 回归不等于模型会遵循规划规则、真实业务代表性或上线验收，也不等于真实实施的端到端验收。

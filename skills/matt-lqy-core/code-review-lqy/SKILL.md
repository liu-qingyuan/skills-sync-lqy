---
name: code-review-lqy
description: 从固定点（commit、branch、tag 或 merge-base）开始沿 Standards 和 Spec 两轴审查变更；Broad Review 后在固定范围内运行 $clean，并对修复与清理做 Focused Closure。用于审查 branch、PR、WIP 或“review since X”。
---

# Code Review

只审查当前 Ticket 或明确授权的交付批次相对 fixed point 的变更：

- **Standards**：直接违反仓库规则或引入可观察回归。
- **Spec**：遗漏、错误实现或超出来源 issue / spec。Spec finding 只针对用户可见行为的缺失或错误。“缺少某个防御性检查、状态或校验”不构成 `Critical` / `High`，除非能指出一条真实会发生（不是假想）的数据损坏或重复对外动作路径；多出来的防御代码属于超出 spec。

不得增加第三审查轴或主动加载通用设计 smell checklist；架构问题只有在直接违反仓库 Standards 或来源 Spec，并有具体影响证据时才作为 finding。`$clean` 是 Broad Review 后的受限变换，不是新的审查轴，其发现不得追加为 reviewer findings。只读约束仅适用于 reviewer agents；主流程可以按步骤 3 和 4 修改工作区。

默认使用中文。issue tracker 配置见 `docs/agents/issue-tracker.md`；缺失时提示用户显式运行 `$setup-matt-pocock-skills-lqy`。先搜索当前范围适用的仓库规则，存在的 `CODING_STANDARDS.md`、`CONTRIBUTING.md` 和相关 `AGENTS.md` 必须列为 Standards 来源。

## 流程

1. **固定范围**：没有 fixed point 就询问；引用无效或 diff 为空就停止。记录 `git status --short`、`git diff <fixed-point>`、`git diff --name-only <fixed-point>` 和 `git log <fixed-point>..HEAD --oneline`，并取得来源 spec。存在父 Spec 时读取其当前内容和 Ticket 修订说明，父 Spec 仍是上位依据。交付批次须列明获授权的 Tickets 与实际文件，其它工作不混入；review、clean、修复和验证期间暂停该工作区的并发写入，保证证据来自同一快照。没有 spec 时只跑 Standards。
2. **Broad Review**：有 spec 时把审查分成 Standards 和 Spec 两部分，每部分由一个独立的只读 reviewer 从全新上下文检查，不继承主对话；使用当前会话实际可用的子 agent 能力并行启动、分别报告，不预设平台或工具参数。没有独立 reviewer 能力时停止并说明未完成双轴 review，不虚构结果。无 spec 时只启动 Standards agent。reviewer 类型按 `docs/agents/agent-runtime.md` 的 `## Review` 选择，缺少该文件时使用当前工具支持的方式，不猜参数；不限制 reviewer 轮数。记录 agent IDs。每个 reviewer 必须明确报告其轴的实现方向为 `accepted` 或 `wrong`；缺少明确结论不得进入 Clean gate。reviewer 禁止使用 GitNexus、index/graph 查询或 `Agent`。
3. **判定与修复**：只有带明确 contract、可观察失败、安全、数据损坏或 cleanup 证据的 `Critical` / `High` findings 阻塞。修复必须是满足已确认验收的最小改动；Spec 内已记录的 Ticket 修订不算越界。禁止 optional hardening、新场景、新抽象或超出父 Spec 与当前实施授权。若修复需要改变父 Spec，主流程暂停当前票及其后续依赖并交还人类决策，不运行 `$clean`；不能以修改 Ticket 代替人类确认 Spec 变更。`Medium`、`Low` 和 heuristic 只写简短 follow-up，不继续调查。实现方向错误、修复需要跨入新上下文或结果为 `Oversized` 时停止，不运行 `$clean`。
4. **Clean gate**：没有 blocking findings，或 blocking fixes 已完成且聚焦验证通过后，重新记录 `git diff --name-only <fixed-point>`，将此时的 changed-files 列表冻结为 file list scope，并运行一次 `$clean`。`$clean` 不得新增范围；如果清理必须改变行为、公开合同、依赖或范围外文件，停止并向用户确认。清理后重新运行相关验证，并记录 `$clean` 是否产生变更及其报告。
5. **Focused Closure**：存在 blocking fixes 或 `$clean` 产生变更时，并行 resume 原来的 agents。只判断原 findings 为 `closed` / `open`，并检查 Broad Review 后的修复与清理是否在原 Standards/Spec 轴上直接引入新的 `Critical` / `High` 问题；不得重扫完整 diff 或未变的原始部分，也不得新增 `Medium`、`Low` 或 heuristic findings。没有 blocking fixes 且 `$clean` 未产生变更时跳过 closure。
6. **停止**：总 review Agent 调用上限为 4，失败调用也计入。resume 失败不得启动替代 reviewer；所有 reviewers 禁止调用 `Agent`。closure 后禁止第三轮或“最终 review”。

Broad Review 分别输出 `## Standards` 和 `## Spec`；Closure 使用对应的 `Closure` 标题。报告默认以 1000 字以内为目标，无问题时简述即可；发现项须保留文件位置、违反的合同、证据与影响，必要证据较多时可更长，不为压缩篇幅遗漏发现项。若实现已超出一个新上下文或横跨多个不相关模块，输出 `Oversized`，不要建议继续扩建。

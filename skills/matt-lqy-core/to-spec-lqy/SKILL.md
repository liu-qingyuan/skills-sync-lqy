---
name: to-spec-lqy
disable-model-invocation: true
description: 把已有讨论整理为最小充分的 spec 并发布到项目 issue tracker；不重新访谈。
---

**最小充分**：综合已有讨论与代码事实，只写影响范围、取舍或验收的信息，不以篇幅或故事数量为目标。足够决策和验收就停止扩写；关键缺口先澄清，不重新访谈或补写未知事实。

第一版先跑通已确认的核心路径，不为完整性补齐系统。范围以用户明确提出或经询问确认的需求为准；安全、鉴权、审核等新增要求，未确认默认不加，不写入方案、故事、决策或验收。

issue tracker 和 triage 标签词汇表应该已经提供；如果没有，提示用户显式运行 `$setup-matt-pocock-skills-lqy`。

issue 标题、正文、评论和完成摘要默认使用中文。labels、命令、路径、代码标识符、配置键和错误原文保留原 token。

## 流程

1. 按需查阅代码、测试、项目术语表（新项目默认 `GLOSSARY.md`）与相关 ADR；沿用领域词汇，不自动更名旧 CONTEXT。事实自己查，真实歧义才问用户。若已发现当前目标成立的必要条件尚未确认，先说明具体依据并讨论，再起草方案。

2. 标出并向用户核实测试 seam：优先已有、最高层位置，尽量少（理想为 1）；新增时也放在最高合适处。

3. 按 `$mermaid-gate-lqy` 判断整体设计图 gate，覆盖跨 Ticket 的变化，不替代各 Ticket 的 gate。

4. 按模板写父 spec，标题为 `Spec: <短标题>`，不是可直接实现的 Ticket。无内容的节写“无”或“不适用”，不凑模板。

5. 在给出最终方案或发布前，按 `$codebase-design-lqy`、`$gitnexus` 和 `$simple` 审核并修订草稿，检查范围、假设、架构、依赖、契约与验证。审查只核对已确认范围：补回遗漏的已确认需求，删除无依据扩写；若发现当前目标成立的必要条件尚未确认，说明具体依据并回到讨论，不自行补进草稿，也不静默省略关键缺口。最多启动一个只读 review agent，应用 `$simple`，只返回审查意见，不修改文件或实施。

6. LQY 保持 GitHub Issues-only，不静默换成 PR 或本地 Markdown tracker。需要发布 GitHub Ralph-ready Spec 时，在生成最终正文前必须读取并执行 [GITHUB-RALPH-PUBLISH.md](GITHUB-RALPH-PUBLISH.md)，使用其中的 resolver 与 publisher，不手工创建 ready issue。`## Git` 必须唯一且为正文最后一个 section，父 spec 不写 `## Blocked by`。

   只讨论或草拟时不加载发布细则；明确不进入 Ralph backlog 的 GitHub 记录不强制添加 `## Git`，也不调用该 publisher。

7. 完成后只提醒用户下一步调用 `$to-tickets-lqy`，然后停止；不自动拆分 Tickets 或实施。

<spec-template>

## Problem Statement

用户的问题、当前影响与成功结果；区分事实和关键业务假设。

## Solution

用户视角的最小解决方案及关键取舍。

## User Stories

覆盖核心目标所需的最小完整范围，不追求篇幅。技术维护说明保护的行为，不虚构故事。

1. 作为 <参与者>，我希望 <能力>，以便 <收益>。

## Implementation Decisions

只列已确认的模块职责、接口、schema/API/交互与架构取舍。按需说明合理并行、共享契约和串行原因，不为并行拆模块；执行方式留待实施阶段选择。

不写具体文件路径或代码；仅当 prototype 的状态机、schema、type shape 等比文字更精确时，内联决策片段并注明来源，不放 demo。

## Testing Decisions

按需列出：

- 公开 seam 的外部行为、合同与失败路径；引用已有测试先例，不测试实现细节。
- 业务假设的判据、验证输入来源与代表性；区分合成/回放/真实样本，注明未覆盖部分。
- 验证配置与拟上线配置的差异、复用和切换条件；验证专用值不默认带上线。

技术验证通过不等于业务验收或可上线；未验证项须说明缺失证据及验收/上线限制。

## Mermaid Gate

记录上级 gate 结论：需要时嵌入或链接当前/目标 Mermaid 图，不需要则说明原因。

## Out of Scope

描述本 spec 范围外的事项。

## Further Notes

仅补充影响实施或验收的遗漏信息，否则写“无”。

</spec-template>

GitHub Ralph-ready spec 在模板内容之后追加唯一且最终的 `## Git`；不要把它插入模板中间。

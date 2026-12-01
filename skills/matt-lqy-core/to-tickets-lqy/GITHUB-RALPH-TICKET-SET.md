# GitHub Ralph-ready Ticket set

仅在拆分获用户批准且需要发布到 GitHub Ralph-ready backlog 时，准备 body/manifest 前读取并执行。有效父 Spec、真实依赖、批准范围与不得修改父 issue 的约束仍以 `SKILL.md` 为准。

先为每个 Ticket 准备一个 Markdown body file。草稿只包含以下三个唯一、有序且非空的 section；不要写 `## Parent`、`## Blocked by` 或 `## Git`，这些持久契约由 publisher 统一生成：

```markdown
## What to build

...

## Acceptance criteria

- [ ] ...

## Mermaid Gate

该 Ticket 按 `$mermaid-gate-lqy` 得出的判断和所需图。
```

再创建一个 JSON manifest。`tickets` 必须按依赖顺序排列；同一组内的 blocker 使用先前 Ticket 的 `id`，已存在的同 branch blocker 使用 `#<issue-number>`：

```json
{
  "tickets": [
    {
      "id": "contract",
      "title": "建立公开 contract",
      "body_file": "contract.md",
      "blocked_by": []
    },
    {
      "id": "consumer",
      "title": "接入 contract consumer",
      "body_file": "consumer.md",
      "blocked_by": ["contract", "#123"]
    }
  ]
}
```

运行 publisher（`<skills-root>` 是已安装 skills 的根目录，见 `docs/agents/agent-runtime.md`；缺少该文件时使用本 skill 实际所在目录的上一级）：

```bash
python3 <skills-root>/to-tickets-lqy/scripts/publish_ticket_set.py \
  --repo <repo-path> \
  --parent <parent-spec-issue-number> \
  --manifest <tickets-manifest.json> \
  [--allow-base-drift]
```

publisher 负责完整事务：

- 回读 open 父 spec，并通过 `ralph-plan-lqy` 的共享 contract validator 验证唯一且最终的 `## Git`。
- 读取同一父 spec 的既有子 Tickets，兼容旧 `#编号` 和新 `标题 — #编号` 的 Parent；父标题更名不改变子 Ticket 的归属。若已有 ready 子 Ticket，则用它确认冻结 contract，并要求父 spec 与全部既有子 Tickets 完整一致。没有 ready 子 Ticket 时使用父 spec 当前 contract。
- 验证每个外部 blocker 具有有效 Git 契约且 `Branch` 与冻结 contract exact match；同 branch 下不同 `Base branch` 或 `Base commit` 可以形成依赖。跨 branch blocker、未知或逆序的内部 blocker 都在写入前停止。
- 调用共享 provisioner fetch `Base branch`、检查 base drift，并创建或复用 branch/worktree/upstream。provision 失败时不创建 Ticket。
- 先创建一个无 ready label 的同 branch publication gate issue，再按依赖顺序创建全部无 ready label 的 Tickets；publisher 统一生成含父 issue 的标题和引用的 `## Parent`、包含 publication gate 和真实依赖的 `## Blocked by`，以及最终 `## Git`。
- 回读并验证 gate 与整组 Ticket 的标题、正文、open 状态、Mermaid Gate 和 Git 契约；全部通过后才按反向依赖顺序应用 `ready-for-agent` 并回读确认。
- 所有 ready 状态确认后，先单独发表评论，成功后再关闭 publication gate，使整组 frontier 同时变为可领取。任何创建、回读、label、label rollback 或评论 API 失败都会让 gate 保持 open；即使部分 Ticket 已带 ready label，Ralph 仍会因 open gate 跳过它们。

## Drift 与失败恢复

如果 provisioner 报告 `base drift`，停止并向用户展示记录的旧 SHA、远程新 SHA 和相关提交摘要，等待明确选择。选择保留旧 SHA 时，在用户明确批准后从头重新运行 publisher 并添加 `--allow-base-drift`；该路径仍只接受 clean、base-ancestor、upstream/remote 同步的目标 branch。选择新 SHA 时先由用户明确批准更新父 spec 的 `Base commit`，然后不带 flag 从头重新验证。不要静默刷新父 spec，也不要默认绕过 drift gate。

worktree dirty 时，只处理本阶段已授权的改动，验证并 commit/push 后重跑 publisher；不得借此实施 Ticket 或接手其它业务改动。无法在此范围内处理时停止并询问用户；禁止 stash、reset、`git clean` 或临时 workspace 绕过 gate。

部分创建、回读或标签失败时，publication gate 保持 open，所有已创建 issues 都不可领取；其中部分 Ticket 可能已经带 `ready-for-agent`，不要手工关闭 gate、补标签或关闭/修改父 spec。修复原因后重新规划如何处理这些 draft issues，避免重复发布。

# Spec 实施入口

Ralph 默认不变；子 agent 入口复用 Spec/Tickets，每个 Ticket 派新的实施 agent 并使用全新上下文，首次派发前由用户选择工作区模式（自动当前分支、自动新分支、全部独立 worktree），自动模式按实际风险决定共享或独立。单一整合者收口，共享写入暂停后验证同一快照。不新增调度平台、配置模式或 Git 字段。

Spec 是目标、范围、Contract、验收与已确认取舍的上位依据；Ticket 可在这些承诺不变时由实施者补充或修订，并在当前 issue 记录原因。需要 Spec 变更时，只暂停当前 Ticket 与依赖它的后续任务，同一 Spec 的独立任务不冻结。当前票保持 open、移除 `ready-for-agent` 并使用已有 `needs-info`；后续票通过既有 open blocker 关系不可领取，不新增标签、Git 字段或暂停服务。人类决策与必要的 Spec 修订落地、Ticket 对齐后，才恢复既有实施授权。

C4：用户/GitHub 为 Context，Git 仓库/AI 会话为 Container，规划/实施/review 为 Component；类图描述文档合同。Module 是规划与实施入口，Interface 是 Spec/Ticket 正文与授权规则；Implementation 隐藏拆分、派发、协调与交付。Depth 来自复用既有 gate/TDD/review，Seam 是 Ticket 与 worker 证据，Adapter 是已有 publisher 与子 agent 能力；合同集中提供 Leverage/Locality。test surface 为调用元数据、安装资源、机器格式与 Git/publisher 程序回归，不用提示词关键词断言推断模型行为，也不宣称运行时锁已验证。入口与场景资料的知识归属见 [Skill 知识与加载结构](skill-loading.md)；以下实施流程与状态约定不因拆文档而改变。

规划以最小充分为准：Spec 拥有目标与关键业务假设，尚未真实跑过的部分只在末尾写一行；Ticket 只引用相关约束并声明用户可见的验收，不按篇幅、故事数或技术层扩写拆票，也不复制验证状态。技术切片不强制真实采样或上线。不新增 Markdown section、Git 字段或 publisher 语义校验。Parent 展示父 issue 标题与引用，旧的仅编号格式仍参与冻结合同识别，父标题变化不改变归属；publication gate 先独立评论成功再关闭。现有 GitHub adapter 从 origin 或唯一 remote 绑定目标，issue/API 调用显式定位该目标，首次创建前核对可达性与仓库名，不依赖 fork 默认仓库。新安装 chief 与 retro 的调用关系见[本轮局部设计](../reports/mattpocock-sync-2026-11-28.md#局部设计-gate)，不新增运行时调度层。

## 架构 / 调用

当前：
```mermaid
flowchart LR
    User["用户选择入口"] --> Plan["Spec 与 Tickets"]
    Plan --> Ralph["默认 Ralph"] --> Single["单 Ticket 实施"]
    Plan --> C["子 agent 整合者"] --> W["仅独立 worktrees"]
    W --> C --> D["逐票合并 review 与交付"]
```

目标：
```mermaid
flowchart LR
    User["用户实施授权"] --> Plan["Spec：目标 假设 验证边界"]
    Plan --> Tickets["最小可验收 Tickets：继承相关约束"]
    Tickets --> Ralph["默认 Ralph"]
    Ralph --> Single["单票实施"] --> Change{"是否改变 Spec 承诺"}
    Change -->|不改变| Refine["修订当前 Ticket 并继续"]
    Refine --> Single
    Change -->|需要改变| Wait["只暂停当前票与后续依赖"]
    Wait --> Human["人类决策与必要 Spec 修订"] --> Refine
    Tickets --> C["承接授权的整合者"]
    C --> Shared["不相交的小任务共享工作区"]
    C --> Isolated["独立提交或滚动整合用 worktrees"]
    Shared --> Change
    Isolated --> Change
    Shared --> Quiet["全部写入结束或协调暂停"]
    Isolated --> Merge["串行合并"]
    Single --> Review["限定交付范围 review 与验证"]
    Quiet --> Review["限定交付范围 review 与验证"]
    Merge --> Review --> Delivery["交付者提交 push 与关闭"]
    Delivery --> Reclaim["按创建记录回收本票临时资源"]
```

## 时序

当前：
```mermaid
sequenceDiagram
    participant C as 整合者
    participant A as 独立 Worker A
    participant B as 独立 Worker B
    C->>A: Ticket 分支与起点 SHA
    C->>B: Ticket 分支与起点 SHA
    A-->>C: commit 与证据
    C->>C: 合并 review 验证并交付 A
    Note over C,B: B 继续独立写入
```

目标：
```mermaid
sequenceDiagram
    participant C as 整合者
    participant A as 共享 Worker A
    participant B as 共享 Worker B
    participant H as 只读辅助
    participant I as 当前 Ticket issue
    participant U as 人类
    Note over C,B: 每票新实施 agent 全新上下文
    C->>A: Ticket 与不相交写入文件
    C->>B: Ticket 与不相交写入文件
    A->>H: 本票查证 不扩大范围
    H-->>A: 证据
    alt Ticket 修订不改变 Spec
        A->>I: 补充事实 修订当前 Ticket
    else 需要 Spec 变更
        A->>I: 记录待决点 保留未完成状态
        A-->>C: 当前票暂停 通知后续依赖范围
        C->>I: 保持 open 移出 ready 标 needs-info
        Note over C,B: 后续依赖不派发 B 独立可继续
        C->>U: 请求 Spec 决策
        U-->>C: 决策及必要 Spec 修订已落实
        C->>I: 对齐当前票后恢复就绪
        C->>A: 重读 Spec 与 Ticket 后重新派发
        Note over C,A: 恢复派发仍使用新实施 agent
    end
    A-->>C: 文件、验证结果与本票临时路径
    Note over C,A: 验收结论受输入与配置的证据边界限制
    C->>B: 协调暂停或等待写入结束
    B-->>C: 已暂停或已交回结果
    C->>C: 完整测试后默认首次启用 Feature 门禁
    C->>C: 纳入新增资产后固定授权批次快照 review 与交付
    C->>C: 逐票关闭后回收已闲置的本票资源
    C->>C: 刷新前沿后继续派发
```

## 状态

当前：
```mermaid
stateDiagram-v2
    [*] --> Eligible
    Eligible --> Running
    Running --> Candidate: 本地 commit
    Candidate --> Integrated: 串行合并
    Integrated --> Delivered: review 验证 push 与关闭
    Delivered --> [*]
```

目标：
```mermaid
stateDiagram-v2
    [*] --> Eligible
    Eligible --> Running: 可安全独立实施
    Running --> Running: Spec 内修订 Ticket 并记录原因
    Running --> WaitingForSpecDecision: 需要改变 Spec
    WaitingForSpecDecision --> Running: 人类决策落实 Spec 与 Ticket 对齐
    note right of WaitingForSpecDecision
        当前票 open 且 needs-info
        仅本票和后续依赖暂停
        独立票继续保持可执行
    end note
    Running --> Candidate: 文件或 commit 与证据
    Candidate --> Snapshot: 共享写入结束或暂停
    Candidate --> Snapshot: 独立提交串行合并
    Snapshot --> Delivered: 有限 review 按证据边界验收与交付
    Snapshot --> Stopped: 范围不明 冲突或门禁失败
    Running --> Stopped: 失败或过大
    Delivered --> [*]: 回收本票临时资源或报告保留原因
    Stopped --> [*]: 保留未完成状态与现场
```

## 文档合同

当前：
```mermaid
classDiagram
    class Ticket
    class GitContract
    class WorkerResult {
        ticket
        worktree_branch
        start_sha
        commit_sha
        tests_and_status
    }
    Ticket --> GitContract : frozen_target
    Ticket --> WorkerResult : isolated_execution
```

目标：
```mermaid
classDiagram
    class Spec
    class Ticket
    Spec --> Ticket : confirmed_goals_contracts_evidence_limits
    note for Ticket "可在 Spec 内修订 不能以改票替代 Spec 决策"
    class GitContract
    class WorkerResult {
        ticket
        workspace_and_files
        commit_if_isolated
        temporary_paths
        tests_and_status
    }
    class DeliveryBatch {
        authorized_tickets
        actual_files
        fixed_point
    }
    Ticket --> GitContract : target_unchanged
    Ticket --> WorkerResult : delegated_execution
    WorkerResult --> DeliveryBatch : one_integrator
```

资源归属：发布者回收发布草稿；单票交付者或整合者依据创建记录回收临时文件和已安全合入的临时 worktree。整合工作区的生命周期跨票，最早在 Spec 交付后回收。既有 checkout、Git 契约目标和 Ralph 状态不属于临时资源。回收不改变交付结论，也不重跑 review 的 `$clean`。

Boundary/Contract/Governance：授权可由主流程传递，规划确认仍不等于实施授权。worker 可在范围内做只读辅助委派，不再拆派实施或绕过 review 预算。共享 worker 不操作 Git/index，整合者在写入全部交回或协调暂停后，对明确授权的文件/批次做完整验证；记录门禁默认开启，尚未安装且未明确关闭时，在 review 前首次启用并将记录/门禁资产纳入批次，再做有限 review 和交付；不要求 setup 授权标记，其它工作不混入。独立 worktree 可本地 commit，支持逐票滚动整合；项目禁止新工作区时不自行绕过。最终 Git/blocker 合同与 publication gate 不变，不与其它实施流程消费同一批任务。review 是单票或明确批次的既有双轴纪律，不按 worker 数增加预算。

# Skill 知识与加载结构

按真实职责和知识需要划分，不按步骤或“规范／流程／例外”机械拆文件。正常调用每次都需要的材料留在 `SKILL.md`；只有部分真实调用用不上的材料才拆出。把同一任务的后半段延后读取，不等于按需加载，也不能据此宣称减少了总读取量。

## Module 与 Interface

- **Interface**：`name`、`description` 与 `SKILL.md` 中的必要 Contract 和主流程。需求来源、角色权限、暂停范围和恢复判据必须留在入口，不能靠可选文件才能发现。
- **Implementation**：已有脚本、必要模板，以及确有不同使用者的 supporting Markdown。同一场景的规则、步骤和失败恢复放在一起；不强制每个 skill 都拆文件，不新增独立 skill、全局 `BASE.md`、dispatcher、registry 或运行时层。
- **Seam / Adapter**：仅真实分支使用条件指针；既有 publisher 与共享 producer adapter 继续拥有 Git/GitHub 协议。文档组织不改变脚本调用、持久格式、runtime 选择或授权。
- **Depth / Leverage / Locality**：目标是减少使用者不需要掌握的知识，而不是增加文件数。正常调用必读的材料合在入口；角色专属资料随所属 skill 整目录安装和同步，不依赖 mirror 或 baseline。

C4 定位：Context 是用户、agent、项目与 GitHub 的协作；Container 是既有 agent 宿主和 CLI，Markdown 不是新运行进程；Component 视角是一项 skill Module，Code 视角是入口、角色资料与现有脚本。下图只描述约定的加载关系，不是自动执行器。

```mermaid
flowchart LR
    Host["既有 agent 宿主"] --> Discovery["name / description：发现能力"]
    subgraph Skill["一个 skill Module：不强制具备全部文件"]
        Discovery -->|"匹配任务后读取"| Entry["SKILL.md：必要 Contract 与主流程"]
        Entry -->|"常规流程直接调用"| Tools["已有 scripts / 模板"]
        Entry -->|"仅真实分支需要"| Context["角色或场景专属资料"]
        Context --> Tools
    end
    Tools --> External["既有 Git / GitHub 协议"]
```

## 当前划分

| Module | 主入口 | 按需资料 |
|---|---|---|
| `to-spec-lqy` | 整理并发布 Spec 是正常任务；写作、审查、Git 契约、发布与停止规则均内联 | 不另设必经的发布文档 |
| `to-tickets-lqy` | 拆分并发布 Tickets 是正常任务；切片、批准、依赖、manifest、发布与恢复规则均内联 | 不另设必经的发布文档 |
| `implement-lqy` | 共同实施纪律、Spec/Ticket 权限、暂停/恢复、worker 分工、过大停止 | `DELIVERY.md` 仅交付者需要；受委派 worker 不负责最终交付，不必读取 |

单票直用及未另设整合者的 Ralph worker 属于交付者，在相关完整测试完成后、正式 review 前读取并执行 `DELIVERY.md`。受委派 worker 实施并交回聚焦证据，由整合者收口。并行整合者沿用 `implement-spec-subagent-lqy` 的快照与交付流程，在 review 前复用该文件的 Feature 章节，逐票关闭后复用「回收临时资源」，不重复执行整套交付。

短 skill 不凑文件数；`grilling-lqy`、`code-review-lqy` 的共同纪律保留内联。`codebase-design-lqy` 的设计参考和 Ralph 的迭代模板沿用现有按需指针。supporting file 不增加发现列表中的 skill，也不代表已读上下文会自动清空。

## 验证面与限制

保留元数据、安装资源、上游一致性、机器命令格式和真实程序行为检查；自然语言关键词存在不作为 agent 遵循规则的证明。指针要求模型主动读取，不是程序强制加载；是否正确分流仍需观察真实使用。文档重排不改变业务状态机或公共协议，不新增八图流程或门禁。

# Skill 知识与加载结构

按知识归属和真实情境划分，不按步骤或“规范／流程／例外”机械拆文件。一个 skill 仍是一个 Module；只讨论、草拟时，不提前读入发布事务或最终交付细则。

## Module 与 Interface

- **Interface**：`name`、`description` 与 `SKILL.md` 中的共同 Contract、主要流程、条件指针。需求来源、角色权限、暂停范围和恢复判据必须留在入口，不能靠可选文件才能发现。
- **Implementation**：同目录场景 Markdown、必要模板与已有脚本。同一场景的规则、步骤和失败恢复放在一起；不新增独立 skill、全局 `BASE.md`、dispatcher、registry 或运行时层。
- **Seam / Adapter**：条件指针是文档加载接缝；既有 publisher 与共享 producer adapter 继续拥有 Git/GitHub 协议。拆文档不改变脚本调用、持久格式、runtime 选择或授权。
- **Depth / Leverage / Locality**：入口说明当前该做什么，不要求调用方提前掌握发布事务；场景知识随所属 skill 整目录安装和同步，不依赖 mirror 或 baseline。

C4 定位：Context 是用户、agent、项目与 GitHub 的协作；Container 是既有 agent 宿主和 CLI，Markdown 不是新运行进程；Component 视角是一项 skill Module，Code 视角是入口、场景文件与现有脚本。下图只描述约定的文档加载关系，不是自动执行器。

```mermaid
flowchart LR
    Host["既有 agent 宿主"] --> Discovery["name / description：发现能力"]
    subgraph Skill["一个 skill Module"]
        Discovery -->|"匹配任务后读取"| Entry["SKILL.md：共同 Contract 与主流程"]
        Entry -->|"当前情境必读"| Context["场景文件：规则、步骤与恢复"]
        Context --> Tools["已有 scripts / 模板"]
    end
    Tools --> External["既有 Git / GitHub 协议"]
```

## 当前划分

| Module | 主入口保留 | 场景文件及必读条件 |
|---|---|---|
| `to-spec-lqy` | 最小充分、确认范围、写作模板、设计审查、发布后停止 | `GITHUB-RALPH-PUBLISH.md`：需要发布 GitHub Ralph-ready Spec 时，生成最终正文前读取；仅讨论或草拟不读 |
| `to-tickets-lqy` | 纵向切片、真实依赖、用户批准、有效父 Spec、不得修改父 issue | `GITHUB-RALPH-TICKET-SET.md`：拆分获批且进入 GitHub Ralph-ready 发布时，准备 body/manifest 前读取 |
| `implement-lqy` | TDD、Spec/Ticket 权限、调整与暂停/恢复、worker 分工、过大停止 | `DELIVERY.md`：单票交付者或整合者完成相关测试后、正式 review 前读取；worker 只交回证据 |

并行整合者沿用 `implement-spec-subagent-lqy` 的快照与交付流程，在原 Feature 步骤读取 `implement-lqy/DELIVERY.md` 的对应章节，不重复执行整套交付。

短 skill 不凑文件数；`grilling-lqy`、`code-review-lqy` 的共同纪律保留内联。`codebase-design-lqy` 的设计参考和 Ralph 的迭代模板沿用现有按需指针。新增场景文件不增加发现列表中的 skill，也不代表已读上下文会自动清空。

## 验证面与限制

保留元数据、安装资源、上游一致性、机器命令格式和真实程序行为检查；自然语言关键词存在不作为 agent 遵循规则的证明。指针是否在正确情境被模型读取、分层是否改善实际执行，仍需观察真实使用。本次仅调整文档组织与维护测试，不改变业务状态机或公共协议，不新增八图流程或门禁。

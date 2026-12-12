---
name: setup-matt-pocock-skills-lqy
disable-model-invocation: true
description: 使用固定 LQY 默认值配置当前 GitHub 仓库的 issue tracker、triage labels、领域文档、agent runtime 与 Feature 微文档门禁。首次使用其他工程 skills 前显式运行。
---

# 设置 Matt Pocock Skills

除 agent runtime 外直接应用以下默认值，不访谈、不提供选项：

- GitHub Issues 是唯一 request、triage 和 Ralph backlog 入口；PR 只走正常 review。
- labels 固定为 `needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。
- 单 context：新项目根目录 `GLOSSARY.md` + `docs/adr/`；既有项目保留明确配置的同一份术语表。
- 使用中文文档和根目录 `AGENTS.md`。
- Agent runtime 是唯一需要确认的一项：Codex、Pi 或 Claude Code，默认当前会话实际运行的 agent。

需要其他 tracker、label 或 multi-context 时，停止并改用 upstream `setup-matt-pocock-skills`；不要扩展本 skill。

## 1. 验证仓库

读取 `git remote -v`、`.git/config`、`AGENTS.md`、`CLAUDE.md`、`docs/agents/`（含已有 `agent-runtime.md`）和 `.gitignore`。

- 没有 GitHub remote 时停止。
- 已有 GitHub remote 时，运行 `gh api repos/{owner}/{repo} --jq .full_name` 核对目标仓库与可达性；失败则停止并说明缺项，不自动初始化或修改 remote。
- 存在 `GLOSSARY-MAP.md` 或未迁移的 `CONTEXT-MAP.md` 时停止；它需要 multi-context setup。
- 除 agent runtime 外，不要求用户确认默认值。

## 2. 选择 agent runtime

只问一个问题：本仓库由哪个 agent 运行 Ralph worker 和 review？选项为 Codex、Pi、Claude Code。推荐值放在首位，用户一词即可确认：

- 已有 `docs/agents/agent-runtime.md` 时，推荐其中已记录的 runtime；切换只在用户明确选择其他项时发生。
- 否则推荐当前会话实际运行的 agent（例如 Claude Code 会话的环境中存在 `CLAUDECODE=1`）。无法判断时不预选，直接询问。

review 不单独选择，始终与该 runtime 一致。

按选择从对应模板写入 `docs/agents/agent-runtime.md`，把 `{{skills-root}}` 替换为本 skill 实际安装目录的上一级（即已安装 skills 的根目录）：

- [agent-runtime-codex.md](agent-runtime-codex.md)
- [agent-runtime-pi.md](agent-runtime-pi.md)
- [agent-runtime-claude-code.md](agent-runtime-claude-code.md)

选择 Claude Code 时，另外处理两份本地文件（均已被 `.gitignore` 忽略）：

- `CLAUDE.md`：不存在时创建，内容只有 `@AGENTS.md`；已存在但缺少该行时在末尾追加，不改写其他内容。
- `.claude/agents/lqy-reviewer.md`：从 [templates/claude-code-reviewer.md](templates/claude-code-reviewer.md) 写入；已存在且内容不同时先展示差异并确认后再覆盖。新定义下次会话生效。

## 3. 写入配置

在根目录 `AGENTS.md` 中创建或就地更新唯一的 `## Agent skills` 区块，保留其他内容：

```markdown
## Agent skills

### Issue tracker

GitHub Issues only；PR 不进入 triage 或 Ralph。见 `docs/agents/issue-tracker.md`。

### Triage labels

使用 `needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。见 `docs/agents/triage-labels.md`。

### Domain docs

单 context：根目录 `GLOSSARY.md` + `docs/adr/`。见 `docs/agents/domain.md`。

### Agent runtime

<Codex / Pi / Claude Code>；Ralph worker、review 绑定和 skills 根目录见 `docs/agents/agent-runtime.md`。切换 runtime 时只改该文件。

### Feature records

默认开启，真实能力通过测试后在交付时接续；已启用时先执行 `./.feature-docs/run list`，只读相关记录。启用、维护与交付见 `docs/agents/feature-docs.md`。

### Workflow

规划阶段结束后只提示下一步，等待用户明确调用；确认规划不等于授权实施。实施指定 Ticket 或启动 Ralph 须有用户明确授权；用户也可明确授权 `$implement-spec-subagent-lqy` 并行实施，授权可由主流程派发到 worker；工作区按项目约定选择，Ralph 仍默认。规划阶段的子 agent 仅可只读查证或审查，不能实施。
```

先读取既有 Domain docs pointer；若指定旧 `CONTEXT.md`，或未配置但仅有该文件，保留其路径并替换上述示例及 domain 模板中的默认路径。不得自动迁移或双写术语表。

从本 skill 的模板创建或更新以下 setup-owned 文档；保留无冲突的项目补充说明：

- [issue-tracker-github.md](issue-tracker-github.md) → `docs/agents/issue-tracker.md`
- [triage-labels.md](triage-labels.md) → `docs/agents/triage-labels.md`
- [domain.md](domain.md) → `docs/agents/domain.md`
- [feature-docs.md](feature-docs.md) → `docs/agents/feature-docs.md`
- 第 2 步所选 `agent-runtime-*.md` → `docs/agents/agent-runtime.md`

确保 `.gitignore` 包含以下规则。只追加缺失项，不重排现有内容：

```gitignore
.ralph/
AGENTS.md
.claude/
CLAUDE.md
```

## 4. Feature 记录门禁

Feature 门禁默认开启，不另行要求激活或授权标记。按 [feature-docs.md](feature-docs.md) 的“首次启用与延后接续”处理：已有真实能力且业务测试通过时安装；尚未具备则暂缓，后续实施交付直接接续，无需重跑完整 setup。工具和模板均由本 skill 提供；明确关闭决定优先，不创建虚假记录或覆盖冲突 hooks。此默认值不授权业务实施或启动 Ralph。

## 5. 标签与验证

只有用户明确执行此 setup 时，用 `gh api --paginate repos/{owner}/{repo}/labels --jq '.[].name'` 读取 GitHub 现有标签，并用 `gh api repos/{owner}/{repo}/labels -f name=<label> -f color=<hex>` 补齐上述五个固定标签中缺失的项；不删除、重命名或覆盖已有标签，不顺手标记 issues 或启动 Ralph。创建失败时说明权限或错误，不擅自改 token / 凭据配置。

确认五个约定文档存在、`AGENTS.md` 只有一个 `## Agent skills` 区块、PR policy 为 Issues-only，且 `.gitignore` 包含四条规则。报告所选 agent runtime 与已写入的本地文件，以及修改文件及门禁的实际状态：已启用及纳管范围、待启用及缺少的条件，或明确关闭/冲突；不将暂缓报告成已安装，也不将指纹一致报告成业务测试通过。

# issue tracker：GitHub

此仓库使用 GitHub issues 跟踪请求、spec 和 Ticket。使用 `gh api`（REST）进行所有操作；`{owner}/{repo}` 由 `gh` 按当前仓库填充。

## 惯例

- **创建问题**：`gh api repos/{owner}/{repo}/issues -f title="..." -f body="..."`。对多行体使用 `-F body=@<file>` 或定界符配 `-F body=@-`。
- **阅读问题**：`gh api repos/{owner}/{repo}/issues/<number> --jq '{number, title, body, state, labels: [.labels[].name]}'` 和 `gh api repos/{owner}/{repo}/issues/<number>/comments --paginate --jq '.[].body'`，读取完整标题、正文、标签和评论。
- **列出问题**：`gh api --paginate "repos/{owner}/{repo}/issues?state=open&per_page=100" --jq '[.[] | select(.pull_request | not) | {number, title, body, labels: [.labels[].name]}]'`，带有适当的 `labels=` 和 `state=` 查询参数；REST 列表含 PR，须按 `pull_request` 过滤；评论按“阅读问题”逐个读取。
- **对问题发表评论**：`gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."`
- **应用/删除标签**：`gh api repos/{owner}/{repo}/issues/<number>/labels -f "labels[]=..."` / `gh api --method DELETE repos/{owner}/{repo}/issues/<number>/labels/<label>`
- **关闭**：先用 `gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."` 发布说明，成功后再运行 `gh api --method PATCH repos/{owner}/{repo}/issues/<number> -f state=closed`。
- **Blocking**：使用 GitHub 原生 issue dependencies：`gh api --method POST repos/{owner}/{repo}/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`。database id 用 `gh api repos/{owner}/{repo}/issues/<n> --jq .id` 获取，不是 `#number` 或 `node_id`。原生依赖不可用时回退到正文 `Blocked by`；Ralph-ready 正文仍须保留下方固定契约。
- **统计开放 blockers**：`gh api repos/{owner}/{repo}/issues/<n> --jq .issue_dependencies_summary.blocked_by` 只统计开放 blockers，0 表示无开放 blocker。

从 `git remote -v` 推断仓库。fork 中 `gh` 可能默认指向上游；每个会话首次创建 issue 前，用 `gh api repos/{owner}/{repo} --jq .full_name` 核对实际目标。只向用户指定的目标仓库发布；若目标不符，先请用户确认，不向 skill 来源仓库误发业务 issue。

## 语言约定

issue 标题、正文、评论和完成摘要默认使用中文。labels、命令、路径、代码标识符、配置键和错误原文保留原 token。

## Triage 请求入口

只有用户显式运行 setup 时，才补齐配置中缺失的固定标签；不删除、重命名或覆盖已有标签，不顺手标记 issues 或启动 Ralph。

**PR 作为请求入口：否。** 外部 PR 不进入 issue triage 状态机，也不进入 Ralph issue backlog。PR 继续使用正常 review 流程。

## Ralph-ready issue 契约

所有进入 Ralph backlog 的可实现 issue 必须是 open + `ready-for-agent`，并包含以下固定 section：

```markdown
## Blocked by

- #<issue-number>，或 `None — can start immediately`

## Git

- Branch: `<target-branch>`
- Base branch: `<base-ref>`
- Base commit: `<full-40-character-sha>`
```

- 一个 spec 恰好绑定一个 branch；首个子 Ticket 进入 `ready-for-agent` 后冻结完整 `## Git`，父 spec 与同一 spec 的所有子 Tickets 必须继续与该 contract 完整一致。
- 未显式指定 `Branch` 时，使用 producer 的 `--repo` 所在 worktree 当前 attached branch；主 worktree 因此仍默认 `main`，已有 feature worktree 则保留其 exact branch。detached 时回退远程默认分支。不得自动生成 feature slug branch。
- 非主分支必须来自用户显式指定，或来自 producer 当前所在的已 attached worktree；不得因为发现其他 worktree 而自行选择 branch。
- 多 Ticket 工作必须先由 `to-spec-lqy` 建立父 spec；`to-tickets-lqy` 不自行发明另一套 Git 契约。
- `triage-lqy` 可为直接实现的单个 issue 建立 Git 契约；PR 不应用此契约。
- `Base commit` 是不可变的启动锚点。首个 Ticket 加入 `ready-for-agent` 后，不自动修改 branch、base branch 或 base commit。
- 当前不支持跨 branch `Blocked by`。外部 blocker 必须有有效 Git contract 且 `Branch` exact match；同 branch 的不同 spec 可以使用不同 `Base branch` 或 `Base commit`。
- `ready-for-agent` 是生产流程的最后提交点：Git 契约、worktree、正文和 blockers 全部验证后才应用。
- `to-spec-lqy`、`to-tickets-lqy` 和 `triage-lqy` 的 Ralph-ready 流程依赖已安装的 `ralph-plan-lqy` 共享验证与 worktree provision 脚本。

## Branch worktree

- 主分支使用主 worktree；显式指定的非主分支各自使用独立 `git worktree`。一个 worktree 同时只运行一个持有本地 OS 文件锁的 Ralph。
- 未指定 branch 时不创建 branch 或 worktree。显式指定的新 branch 若已存在，则按 exact branch 检查和复用，不自动追加随机后缀。
- 非主分支 worktree 默认位于主 worktree 同级目录，名称为 `<repo-name>-<branch-slug>`。
- 已有 worktree 通过 `git worktree list --porcelain` 和 exact branch 匹配，不通过目录名猜测。
- provision 可以创建 branch、worktree 和对应远程 upstream，但不能 reset、rebase、force-push、覆盖或删除已有内容。
- `to-spec-lqy` 在创建 Ralph-ready 父 spec 前完成 provision；后续 producer 复用同一 exact worktree。
- linked worktree 自动共享 Git config 和 ignore 规则；local-config allowlist 只复制 ignored/untracked 的 `.codex/config.toml` regular file，其他 ignored 内容、trust 和运行时 session 不复制。
- worktree dirty 时，producer agent 完成可确认的改动，验证并 commit/push 后重试。仅在意图不明时询问用户；禁止绕过 gate。
- Ralph 只处理当前 branch 的 Tickets，按 issue number 升序选择，并忽略 assignees。
- `.ralph/` 是每个 worktree 的本地运行状态，不提交。

## 可选子 agent 实施

用户授权并行实施后，可由主流程派发 `implement-spec-subagent-lqy`。父子 Git/blocker 合同仍指向最终集成目标；工作区模式由用户在首次派发前选择，临时工作分支不改合同。共享 worker 不操作 Git/index，独立 worktree 可本地 commit；最终 review、验证、push/关闭由单一整合者负责。共享写入结束或协调暂停后才收口，不能提前释放依赖或与 Ralph 消费同一批 Tickets。

## 当 skill 说“发布到 issue tracker”时

创建 GitHub issue。若它将进入 Ralph backlog，必须先满足上述 Ralph-ready issue 契约。

## 当 skill 说“获取相关 Ticket”时

运行 `gh api repos/{owner}/{repo}/issues/<number>` 读取正文和标签（返回含 `pull_request` 的是 PR，不是 issue），再用 `gh api repos/{owner}/{repo}/issues/<number>/comments --paginate --jq '.[].body'` 读取评论。

## Wayfinding operations

由 `wayfinder-lqy` 使用。Wayfinder 的 map、claim 和 frontier 是独立工作流，不改变 Ralph branch worker 的领取规则。map 和 Decision tickets 只用 wayfinder 标签，不带 `ready-for-agent` 或其它 triage 状态；取得真实 issue ids 后再交叉引用，不能留下 `#<n>` 占位。路线明确后由 to-spec / to-tickets 发布独立实施契约。

- **Map**：带 `wayfinder:map` 标签的 issue，正文保存 Notes、Decisions-so-far 和 Fog。
- **Child Ticket**：map 已取得 id 后，创建 child 并用 `gh api --method POST repos/{owner}/{repo}/issues/<map-id>/sub_issues -F sub_issue_id=<child-db-id>` 挂为 sub-issue。不可用时用真实 child ids 的 task list，并在 child body 引用真实 map id。Labels：`wayfinder:<type>`（`research`/`prototype`/`grilling`/`task`），不写占位链接。被 claim 后，把 Ticket assign 给驱动它的 dev。
- **Blocking**：见上方惯例中的 Blocking 与“统计开放 blockers”；原生依赖不可用时回退到正文 blocker 表达。
- **Claim**：Wayfinder 可以把 child Ticket assign 给驱动它的 dev。Ralph backlog 不使用 assignee claim。
- **Resolve**：评论结果、关闭 child，并在 map 的 Decisions-so-far 中追加 context pointer。

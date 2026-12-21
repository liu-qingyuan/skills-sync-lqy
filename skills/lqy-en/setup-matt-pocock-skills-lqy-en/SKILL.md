---
name: setup-matt-pocock-skills-lqy-en
disable-model-invocation: true
description: Configure the current GitHub repo's issue tracker, triage labels, domain docs, agent runtime and Feature micro-doc gate with fixed LQY defaults. Run explicitly before first using the other engineering skills.
---

# Set up Matt Pocock Skills

Apply the following defaults directly, apart from the agent runtime — no interview, no options:

- GitHub Issues is the only entry point for requests, triage and the Ralph backlog; PRs only go through normal review.
- Labels are fixed as `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`.
- Single context: new projects use root `GLOSSARY.md` + `docs/adr/`; existing projects keep the single glossary they have explicitly configured.
- Use English docs and a root `AGENTS.md`.
- The agent runtime is the only item that needs confirmation: Codex, Pi or Claude Code, defaulting to the agent actually running the current session.

If another tracker, other labels or multi-context are needed, stop and use upstream `setup-matt-pocock-skills` instead; do not extend this skill.

## 1. Verify the repository

Read `git remote -v`, `.git/config`, `AGENTS.md`, `CLAUDE.md`, `docs/agents/` (including any existing `agent-runtime.md`) and `.gitignore`.

- Stop if there is no GitHub remote.
- If there is a GitHub remote, run `gh api repos/{owner}/{repo} --jq .full_name` to check the target repo and that it is reachable; on failure, stop and explain what is missing. Do not initialize or modify the remote automatically.
- Stop if `GLOSSARY-MAP.md` or an unmigrated `CONTEXT-MAP.md` exists; that needs a multi-context setup.
- Apart from the agent runtime, do not ask the user to confirm defaults.

## 2. Choose the agent runtime

Ask exactly one question: which agent runs the Ralph worker and review for this repo? The options are Codex, Pi and Claude Code. Put the recommended value first, so the user can confirm with one word:

- If `docs/agents/agent-runtime.md` already exists, recommend the runtime recorded there; switching happens only when the user explicitly picks another option.
- Otherwise recommend the agent actually running the current session (for example, `CLAUDECODE=1` is present in the environment of a Claude Code session). If you cannot tell, do not preselect; just ask.

Review is not chosen separately; it always matches that runtime.

Write `docs/agents/agent-runtime.md` from the matching template for the choice, replacing `{{skills-root}}` with the parent directory of this skill's actual install directory (that is, the root directory of the installed skills):

- [agent-runtime-codex.md](agent-runtime-codex.md)
- [agent-runtime-pi.md](agent-runtime-pi.md)
- [agent-runtime-claude-code.md](agent-runtime-claude-code.md)

When Claude Code is chosen, also handle two local files (both already ignored by `.gitignore`):

- `CLAUDE.md`: create it if missing, containing only `@AGENTS.md`; if it exists but lacks that line, append it at the end without rewriting anything else.
- `.claude/agents/lqy-reviewer.md`: write it from [templates/claude-code-reviewer.md](templates/claude-code-reviewer.md); if it exists with different content, show the diff and confirm before overwriting. The new definition takes effect next session.

## 3. Write the configuration

Create or update in place the single `## Agent skills` block in the root `AGENTS.md`, keeping all other content:

```markdown
## Agent skills

### Issue tracker

GitHub Issues only; PRs do not enter triage or Ralph. See `docs/agents/issue-tracker.md`.

### Triage labels

Use `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single context: root `GLOSSARY.md` + `docs/adr/`. See `docs/agents/domain.md`.

### Agent runtime

<Codex / Pi / Claude Code>; Ralph worker, review binding and skills root are in `docs/agents/agent-runtime.md`. To switch runtime, change only that file.

### Feature records

On by default; picked up at delivery once a real capability passes its tests. When enabled, run `./.feature-docs/run list` first and read only the relevant records. Enabling, maintenance and delivery: see `docs/agents/feature-docs.md`.

### Workflow

After a planning phase ends, only suggest the next step and wait for the user's explicit invocation; confirming a plan is not authorization to implement. Implementing a given Ticket or starting Ralph requires explicit authorization from the user; the user may also explicitly authorize `$implement-spec-subagent-lqy-en` for parallel implementation, and that authorization can be passed by the main flow to workers; the workspace is chosen per project convention, and Ralph remains the default. Subagents in a planning phase may only do read-only verification or review; they cannot implement.
```

Read the existing Domain docs pointer first; if it points to a legacy `CONTEXT.md`, or nothing is configured but only that file exists, keep its path and substitute it for the default path in the example above and in the domain template. Do not automatically migrate or double-write the glossary.

Create or update the following setup-owned docs from this skill's templates; keep non-conflicting project additions:

- [issue-tracker-github.md](issue-tracker-github.md) → `docs/agents/issue-tracker.md`
- [triage-labels.md](triage-labels.md) → `docs/agents/triage-labels.md`
- [domain.md](domain.md) → `docs/agents/domain.md`
- [feature-docs.md](feature-docs.md) → `docs/agents/feature-docs.md`
- The `agent-runtime-*.md` chosen in step 2 → `docs/agents/agent-runtime.md`

Make sure `.gitignore` contains the following rules. Only append missing entries; do not reorder existing content:

```gitignore
.ralph/
AGENTS.md
.claude/
CLAUDE.md
```

## 4. Feature records gate

The Feature gate is on by default, with no separate activation or authorization marker required. Handle it per "First enablement and deferred pickup" in [feature-docs.md](feature-docs.md): install when a real capability already exists and business tests pass; if not yet, defer, and later implementation delivery picks it up directly without rerunning the full setup. Tooling and templates are both provided by this skill; an explicit opt-out decision takes precedence; do not create fake records or overwrite conflicting hooks. This default does not authorize business implementation or starting Ralph.

## 5. Labels and verification

Only when the user explicitly runs this setup, read the existing GitHub labels with `gh api --paginate repos/{owner}/{repo}/labels --jq '.[].name'` and add any of the five fixed labels above that are missing with `gh api repos/{owner}/{repo}/labels -f name=<label> -f color=<hex>`; do not delete, rename or overwrite existing labels, and do not label issues or start Ralph along the way. If creation fails, explain the permission problem or error; do not change token / credential configuration on your own.

Confirm that the five convention docs exist, that `AGENTS.md` has exactly one `## Agent skills` block, that the PR policy is Issues-only, and that `.gitignore` contains the four rules. Report the chosen agent runtime and the local files written, plus the modified files and the actual state of the gate: enabled and its managed scope, pending and the missing conditions, or explicitly off / conflicting. Do not report a deferral as installed, and do not report a matching fingerprint as business tests passing.

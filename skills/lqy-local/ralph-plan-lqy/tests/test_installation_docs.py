from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]


def lqy_skill_file(name: str) -> Path:
    source = REPO_ROOT / "skills" / "matt-lqy-core" / name / "SKILL.md"
    return source if source.exists() else SKILL_ROOT.parent / name / "SKILL.md"


class InstallationDocsTests(unittest.TestCase):
    def test_default_prompt_filters_parent_specs_before_the_gate(self) -> None:
        prompt = (SKILL_ROOT / "templates" / "issue-backlog-prompt.md").read_text(encoding="utf-8")

        backlog_section = prompt.split("# Backlog", 1)[1].split("# 任务选择", 1)[0]
        backlog_command = backlog_section.split("```bash", 1)[1].split("```", 1)[0]

        self.assertIn('test("^\\\\s*Spec\\\\s*:"; "i")', prompt)
        self.assertIn("--limit 1000", backlog_command)
        self.assertIn("--json number,title", backlog_command)
        self.assertIn("{number,title}", backlog_command)
        self.assertNotIn("body", backlog_command)
        self.assertIn("禁止启动嵌套 Ralph", prompt)
        self.assertIn("python3 <skills-root>/ralph-plan-lqy/scripts/check_ready_issue_unblocked.py", prompt)
        self.assertNotIn("~/.agents", prompt)
        self.assertLess(prompt.index("--jq"), prompt.index("check_ready_issue_unblocked.py"))

    def test_worker_comes_from_the_project_agent_runtime(self) -> None:
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = skill.split("---", 2)[1]
        execution = skill.split("## 执行", 1)[1]

        self.assertIn("docs/agents/agent-runtime.md", frontmatter)
        self.assertIn("templates/issue-backlog-prompt.md", skill)
        self.assertIn("直接调用即启动", skill)
        self.assertIn("明确要求只规划或不运行时除外", skill)
        self.assertIn("缺失时停止并提示用户显式运行 `$setup-matt-pocock-skills-lqy`", execution)
        self.assertIn("`## Ralph worker`", execution)
        self.assertIn("不要自动重试或换 worker", execution)
        for hardcoded in ("--agent", "run_ralph", "PI_RUN_RALPH_WORKER", "~/.agents"):
            self.assertNotIn(hardcoded, skill)

    def test_branch_worker_contract_is_published(self) -> None:
        if not (REPO_ROOT / "README.md").exists():
            self.skipTest("requires the source checkout")

        expected_fragments = {
            REPO_ROOT / "README.md": (
                "## Git-bound Ralph 工作流",
                "直接调用 `$ralph-plan-lqy` 即按 `docs/agents/agent-runtime.md` 的 worker 启动",
                "`run_ralph` 工具",
                "完全忽略 assignees",
                "PR 不进入 Ralph issue backlog",
                "不会自动合并、删除 branch 或清理 worktree",
            ),
            SKILL_ROOT / "agents" / "openai.yaml": (
                "branch-aware",
                "docs/agents/agent-runtime.md",
            ),
            SKILL_ROOT / "LOCALIZATION.md": (
                "端到端验证",
                "不使用 assignee claim",
                "不自动清理 branch/worktree",
                "Dirty recovery",
                ".codex/config.toml",
                "直接调用即按项目 `docs/agents/agent-runtime.md` 的 `## Ralph worker` 启动",
            ),
            REPO_ROOT / "skills" / "matt-lqy-core" / "to-tickets-lqy" / "SKILL.md": (
                "只处理本阶段已授权的改动",
                "不得借此实施 Ticket",
                "commit/push 后重跑 publisher",
                "禁止 stash",
            ),
            REPO_ROOT / "skills" / "matt-lqy-core" / "triage-lqy" / "SKILL.md": (
                "由 agent 完成可确认的改动",
                "commit/push 后重跑 publisher",
                "禁止 stash",
            ),
            REPO_ROOT
            / "skills"
            / "matt-lqy-core"
            / "setup-matt-pocock-skills-lqy"
            / "issue-tracker-github.md": (
                "branch 内按 issue number 升序",
                "当前 branch 没有可领取 Ticket",
                "malformed Git 契约",
            ),
        }

        for path, fragments in expected_fragments.items():
            text = path.read_text(encoding="utf-8")
            for fragment in fragments:
                with self.subTest(path=path, fragment=fragment):
                    self.assertIn(fragment, text)

    def test_review_budget_is_consistent_across_workflow(self) -> None:
        prompt = (SKILL_ROOT / "templates" / "issue-backlog-prompt.md").read_text(encoding="utf-8")
        implement = lqy_skill_file("implement-lqy").read_text(encoding="utf-8")
        review_path = lqy_skill_file("code-review-lqy")
        review = review_path.read_text(encoding="utf-8")

        for text in (prompt, review):
            with self.subTest(document=text[:80]):
                self.assertIn("broad", text.lower())
                self.assertIn("focused closure", text.lower())
                self.assertIn("4", text)
                self.assertIn("第三轮", text)
                self.assertIn("GitNexus", text)

        self.assertIn("不限制 reviewer 轮数", prompt)
        self.assertIn("`## Review`", prompt)
        self.assertNotIn("max_turns:", prompt)
        self.assertNotRegex(prompt, r"最多 \d+ 轮")
        self.assertIn("不限制 reviewer 轮数", review)
        self.assertNotRegex(review, r"最多 \d+ 轮")
        self.assertNotIn("max_turns:", review)
        self.assertIn("$code-review-lqy", implement)
        self.assertIn("唯一来源", implement)
        self.assertNotIn("max_turns:", implement)

        self.assertIn("resume 原来的 agents", review)
        self.assertIn("失败调用也计入", review)
        self.assertIn("替代 reviewer", review)
        self.assertIn("不得重扫完整 diff", review)
        self.assertIn("optional hardening", review)
        self.assertNotIn("Fowler", review)
        self.assertFalse((review_path.parent / "references" / "fowler-smells.md").exists())
        self.assertIn("超出一个新上下文", implement)
        self.assertIn("ready-for-agent` 替换为 `needs-triage", prompt)
        self.assertIn("不要用更多 reviewer", prompt)


if __name__ == "__main__":
    unittest.main()

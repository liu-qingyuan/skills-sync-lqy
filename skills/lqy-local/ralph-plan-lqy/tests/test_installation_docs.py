from __future__ import annotations

import shlex
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]


class InstallationDocsTests(unittest.TestCase):
    def test_default_prompt_has_compact_backlog_query(self) -> None:
        prompt = (SKILL_ROOT / "templates" / "issue-backlog-prompt.md").read_text(encoding="utf-8")
        backlog_command = prompt.split("# Backlog\n", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
        argv = shlex.split(backlog_command.replace("\\\n", " "))

        self.assertEqual(["gh", "api", "--paginate"], argv[:3])
        self.assertEqual(
            "repos/{owner}/{repo}/issues?labels=ready-for-agent&state=open&sort=created&direction=asc&per_page=100",
            argv[3],
        )
        self.assertEqual(
            r'sort_by(.number) | map(select((.pull_request | not) and (.title | test("^\\s*Spec\\s*:"; "i") | not)))[] | {number,title}',
            argv[argv.index("--jq") + 1],
        )

    def test_completion_token_matches_ralph_promise_contract(self) -> None:
        prompt = (SKILL_ROOT / "templates" / "issue-backlog-prompt.md").read_text(encoding="utf-8")
        token = prompt.split("只输出：\n\n```text\n", 1)[1].split("\n```", 1)[0]
        runtime_root = SKILL_ROOT.parents[1] / "matt-lqy-core" / "setup-matt-pocock-skills-lqy"

        for runtime_doc in sorted(runtime_root.glob("agent-runtime-*.md")):
            with self.subTest(runtime_doc.name):
                argv = shlex.split(runtime_doc.read_text(encoding="utf-8").replace("\\\n", " "))
                promise = argv[argv.index("--completion-promise") + 1]
                self.assertEqual(f"<promise>{promise}</promise>", token)


if __name__ == "__main__":
    unittest.main()

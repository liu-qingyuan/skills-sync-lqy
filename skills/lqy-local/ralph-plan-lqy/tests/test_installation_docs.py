from __future__ import annotations

import shlex
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]


class InstallationDocsTests(unittest.TestCase):
    def test_default_prompt_has_compact_backlog_query(self) -> None:
        prompt = (SKILL_ROOT / "templates" / "issue-backlog-prompt.md").read_text(encoding="utf-8")
        backlog_command = prompt.split("# Backlog\n", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
        argv = shlex.split(backlog_command)

        self.assertEqual(["gh", "issue", "list"], argv[:3])
        self.assertEqual("1000", argv[argv.index("--limit") + 1])
        self.assertEqual("number,title", argv[argv.index("--json") + 1])
        self.assertEqual(
            r'sort_by(.number) | map(select(.title | test("^\\s*Spec\\s*:"; "i") | not))[] | {number,title}',
            argv[argv.index("--jq") + 1],
        )


if __name__ == "__main__":
    unittest.main()

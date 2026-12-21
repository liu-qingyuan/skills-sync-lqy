from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


def make_executable(path: Path) -> None:
    """chmod +x; on Windows give an extensionless stub a setuptools `.exe` launcher instead."""
    if os.name != "nt" or path.suffix:
        path.chmod(0o755)
        return
    import shutil
    import setuptools

    source = path.read_text(encoding="utf-8")
    if source.startswith("#!"):
        source = source.split("\n", 1)[1]
    # `-X utf8` makes the stub print UTF-8 like the real gh and git do.
    path.with_name(path.name + "-script.py").write_text(f'#!"{sys.executable}" -X utf8\n{source}', encoding="utf-8")
    shutil.copyfile(Path(setuptools.__file__).with_name("cli-64.exe"), path.with_name(path.name + ".exe"))
    path.unlink()


SKILL_DIR = Path(__file__).resolve().parents[1]
GATE = SKILL_DIR / "scripts" / "check_ready_issue_unblocked.py"
CONTRACT_VALIDATOR = SKILL_DIR / "scripts" / "git_contract.py"
BASE_COMMIT = "02b192be4d60ed1f57f27231b7e1d0b31fb5eec2"


def ticket_body(*, branch: str = "main", blocked_by: str = "None - can start immediately") -> str:
    return textwrap.dedent(
        f"""
        ## What to build

        Test ticket.

        ## Blocked by

        {blocked_by}

        ## Git

        - Branch: `{branch}`
        - Base branch: `origin/main`
        - Base commit: `{BASE_COMMIT}`
        """
    ).strip()


def issue_fixture(
    *,
    number: int = 2,
    title: str = "Ticket",
    state: str = "OPEN",
    body: str | None = None,
    **extra: object,
) -> dict[str, object]:
    return {
        "number": number,
        "title": title,
        "state": state,
        "labels": [{"name": "ready-for-agent"}],
        "body": ticket_body() if body is None else body,
        **extra,
    }


class EligibilityGateCliTests(unittest.TestCase):
    def run_contract_validator(self, body: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CONTRACT_VALIDATOR)],
            input=body,
            check=False,
            capture_output=True,
            text=True, encoding="utf-8",
        )

    def test_shared_contract_cli_outputs_structured_contract(self) -> None:
        result = self.run_contract_validator(ticket_body())

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            {
                "base_branch": "origin/main",
                "base_commit": BASE_COMMIT,
                "branch": "main",
            },
            json.loads(result.stdout),
        )

    def test_shared_contract_cli_rejects_malformed_sections(self) -> None:
        valid = ticket_body()
        git_section = valid[valid.index("## Git") :]
        cases = {
            "missing": valid.replace(git_section, ""),
            "unknown field": valid.replace("Base branch", "Remote branch"),
            "wrong order": valid.replace(
                "- Branch: `main`\n- Base branch: `origin/main`",
                "- Base branch: `origin/main`\n- Branch: `main`",
            ),
            "not final": f"{valid}\n\n## Notes\n\nUnexpected trailing section.",
        }

        for name, body in cases.items():
            with self.subTest(name=name):
                result = self.run_contract_validator(body)
                self.assertEqual(3, result.returncode, result.stdout + result.stderr)
                self.assertIn("CONTRACT ERROR", result.stderr)

    def test_shared_contract_cli_parses_the_last_git_section(self) -> None:
        historical = ticket_body(branch="feature/old")
        body = f"{historical}\n\n## History\n\nArchived contract.\n\n{ticket_body()}"

        result = self.run_contract_validator(body)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("main", json.loads(result.stdout)["branch"])

    def test_shared_contract_cli_accepts_uppercase_sha(self) -> None:
        result = self.run_contract_validator(ticket_body().replace(BASE_COMMIT, BASE_COMMIT.upper()))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(BASE_COMMIT.upper(), json.loads(result.stdout)["base_commit"])

    def run_gate(
        self,
        issues: dict[int, dict[str, object]],
        *,
        number: int = 2,
        current_branch: str = "main",
        base_is_ancestor: bool = True,
        git_error: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temp_dir:
            bin_dir = Path(temp_dir)
            gh = bin_dir / "gh"
            git = bin_dir / "git"
            gh.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "issues = json.loads(os.environ['TEST_ISSUES'])\n"
                "prefix = 'repos/{owner}/{repo}/issues/'\n"
                "if len(sys.argv) != 3 or sys.argv[1] != 'api' or not sys.argv[2].startswith(prefix):\n"
                "    print(f'unexpected gh argv: {sys.argv[1:]}', file=sys.stderr)\n"
                "    raise SystemExit(2)\n"
                "issue = issues[sys.argv[2].removeprefix(prefix)]\n"
                "print(json.dumps({**issue, 'state': issue['state'].lower()}))\n",
                encoding="utf-8",
            )
            git.write_text(
                "#!/usr/bin/env python3\n"
                "import os, sys\n"
                "args = sys.argv[1:]\n"
                "if os.environ['TEST_GIT_ERROR'] == '1':\n"
                "    print('simulated git failure', file=sys.stderr)\n"
                "    raise SystemExit(2)\n"
                "if args == ['symbolic-ref', '--quiet', '--short', 'HEAD']:\n"
                "    print(os.environ['TEST_CURRENT_BRANCH'])\n"
                "    raise SystemExit(0)\n"
                "expected_merge_base = ['merge-base', '--is-ancestor', os.environ['TEST_BASE_COMMIT'], 'HEAD']\n"
                "if args == expected_merge_base:\n"
                "    raise SystemExit(0 if os.environ['TEST_BASE_IS_ANCESTOR'] == '1' else 1)\n"
                "print(f'unexpected git argv: {args}', file=sys.stderr)\n"
                "raise SystemExit(1)\n",
                encoding="utf-8",
            )
            make_executable(gh)
            make_executable(git)
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
            env["TEST_CURRENT_BRANCH"] = current_branch
            env["TEST_BASE_IS_ANCESTOR"] = "1" if base_is_ancestor else "0"
            env["TEST_BASE_COMMIT"] = BASE_COMMIT
            env["TEST_GIT_ERROR"] = "1" if git_error else "0"
            env["TEST_ISSUES"] = json.dumps({str(number): issue for number, issue in issues.items()})
            return subprocess.run(
                [sys.executable, str(GATE), str(number)],
                check=False,
                capture_output=True,
                text=True, encoding="utf-8",
                env=env,
            )

    def test_other_branch_is_skipped(self) -> None:
        result = self.run_gate({2: issue_fixture(body=ticket_body(branch="feature/other"))})

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("branch `feature/other` does not match current branch `main`", result.stdout)

    def test_base_commit_must_be_an_ancestor_of_head(self) -> None:
        result = self.run_gate({2: issue_fixture()}, base_is_ancestor=False)

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn(f"base commit `{BASE_COMMIT}` is not an ancestor of HEAD", result.stderr)

    def test_cross_branch_blocker_is_a_contract_error_even_when_closed(self) -> None:
        result = self.run_gate(
            {
                2: issue_fixture(body=ticket_body(blocked_by="- #1")),
                1: issue_fixture(
                    number=1,
                    title="Earlier ticket",
                    state="CLOSED",
                    body=ticket_body(branch="feature/other"),
                ),
            }
        )

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("blocker #1 targets branch `feature/other`, expected `main`", result.stderr)

    def test_concrete_ticket_requires_blocked_by_section(self) -> None:
        body = ticket_body().replace(
            "## Blocked by\n\nNone - can start immediately\n\n",
            "",
        )
        result = self.run_gate({2: issue_fixture(body=body)})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("missing `## Blocked by` section", result.stderr)

    def test_invalid_branch_name_is_a_contract_error(self) -> None:
        result = self.run_gate({2: issue_fixture(body=ticket_body(branch="invalid branch"))})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("invalid `Branch` Git ref", result.stderr)

    def test_valid_ticket_is_ready(self) -> None:
        result = self.run_gate({2: issue_fixture(assignees=[{"login": "ignored-user"}])})

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("READY #2 Ticket", result.stdout.strip())

    def test_open_same_branch_blocker_is_not_ready(self) -> None:
        result = self.run_gate(
            {
                2: issue_fixture(body=ticket_body(blocked_by="- #1")),
                1: issue_fixture(number=1, title="Earlier ticket"),
            }
        )

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("blocked by open issues: #1", result.stdout)

    def test_spec_decision_pause_blocks_only_ticket_and_downstream(self) -> None:
        parent = "## Parent\n\nShared Spec — #100\n\n"
        issues = {
            1: issue_fixture(number=1, title="Paused ticket", labels=[{"name": "needs-info"}],
                             body=parent + ticket_body()),
            2: issue_fixture(number=2, title="Direct dependent", body=parent + ticket_body(blocked_by="- #1")),
            3: issue_fixture(number=3, title="Transitive dependent", body=parent + ticket_body(blocked_by="- #2")),
            4: issue_fixture(number=4, title="Independent ticket", body=parent + ticket_body()),
        }
        for number, expected in ((1, 2), (2, 2), (3, 2), (4, 0)):
            with self.subTest(ticket=number):
                result = self.run_gate(issues, number=number)
                self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
        issues[1]["labels"] = [{"name": "ready-for-agent"}]
        self.assertEqual(0, self.run_gate(issues, number=1).returncode)
        self.assertEqual(2, self.run_gate(issues, number=2).returncode)
        issues[1]["state"] = "CLOSED"
        self.assertEqual(0, self.run_gate(issues, number=2).returncode)
        self.assertEqual(2, self.run_gate(issues, number=3).returncode)

    def test_parent_spec_title_without_git_contract_is_skipped(self) -> None:
        result = self.run_gate(
            {
                2: issue_fixture(
                    title="Spec: Parent",
                    body="## Problem Statement\n\nLegacy parent spec.",
                )
            }
        )

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("parent spec", result.stdout)

    def test_parent_spec_body_without_git_contract_is_skipped(self) -> None:
        body = textwrap.dedent(
            """
            ## Problem Statement

            Legacy parent spec.

            ## User Stories

            - As a user, I need a result.

            ## Implementation Decisions

            Decide during ticketing.
            """
        ).strip()
        result = self.run_gate({2: issue_fixture(title="Legacy parent", body=body)})

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("parent spec", result.stdout)

    def test_concrete_ticket_without_git_contract_is_a_contract_error(self) -> None:
        body = "## What to build\n\nTest ticket.\n\n## Blocked by\n\nNone - can start immediately"
        result = self.run_gate({2: issue_fixture(body=body)})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("missing `## Git` section", result.stderr)

    def test_malformed_git_contract_is_distinct_from_environment_error(self) -> None:
        malformed = ticket_body().replace("- Base branch: `origin/main`\n", "")
        result = self.run_gate({2: issue_fixture(body=malformed)})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("CONTRACT ERROR #2", result.stderr)

    def test_git_failure_returns_environment_error(self) -> None:
        result = self.run_gate({2: issue_fixture()}, git_error=True)

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("simulated git failure", result.stderr)

    def test_github_failure_returns_environment_error(self) -> None:
        result = self.run_gate({})

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("ERROR #2", result.stderr)

    def test_unparseable_blocked_by_section_is_a_contract_error(self) -> None:
        result = self.run_gate({2: issue_fixture(body=ticket_body(blocked_by="Waiting for another team"))})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("invalid `## Blocked by` section", result.stderr)

    def test_no_blocker_marker_must_not_match_a_substring(self) -> None:
        result = self.run_gate({2: issue_fixture(body=ticket_body(blocked_by="Nonetheless waiting"))})

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()

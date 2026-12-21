from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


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


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from producer_adapter import (  # noqa: E402
    ProducerContractError,
    ProducerToolAdapter,
    ProducerToolError,
)


BASE_COMMIT = "02b192be4d60ed1f57f27231b7e1d0b31fb5eec2"


class ProducerToolAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        subprocess.run(
            ["git", "init", "--initial-branch=main", str(self.repo)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        subprocess.run(
            ["git", "-C", str(self.repo), "remote", "add", "origin", "https://github.com/example/project.git"],
            check=True,
        )
        self.skill_dir = self.root / "ralph-plan-lqy-en"
        self.scripts = self.skill_dir / "scripts"
        self.scripts.mkdir(parents=True)
        self.adapter = ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)

    def write_script(self, name: str, source: str) -> Path:
        path = self.scripts / name
        path.write_text(f"#!/usr/bin/env python3\n{source}", encoding="utf-8")
        make_executable(path)
        return path

    def test_gh_runs_in_the_explicit_repository(self) -> None:
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib\n"
            "print(json.dumps([{'body': os.environ.get('GH_REPO', '<unset>')}, {'body': str(pathlib.Path.cwd())}]))\n",
            encoding="utf-8",
        )
        make_executable(gh)

        with patch.dict(
            os.environ,
            {
                "GH_REPO": "wrong/project",
                "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            },
        ):
            output = self.adapter.issue_comments(10)

        self.assertEqual(("<unset>", str(self.repo.resolve())), output)

    def test_issue_calls_bind_origin_despite_upstream_and_wrong_environment(self) -> None:
        subprocess.run(
            ["git", "-C", str(self.repo), "remote", "add", "upstream", "https://github.com/upstream/project.git"],
            check=True,
        )
        adapter = ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "args = sys.argv[1:]\n"
            "target = args[args.index('--hostname') + 1] + '/' + args[1] if '--hostname' in args else 'upstream/project'\n"
            "print(json.dumps([{'body': target}, {'body': str(pathlib.Path.cwd())}, "
            "{'body': str(os.environ.get('GH_REPO'))}]))\n",
            encoding="utf-8",
        )
        make_executable(gh)
        with patch.dict(os.environ, {"GH_REPO": "wrong/project", "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}):
            target, cwd, environment_repo = adapter.issue_comments(7)
        self.assertEqual("github.com/repos/example/project/issues/7/comments?per_page=100", target)
        self.assertEqual(str(self.repo.resolve()), cwd)
        self.assertEqual("None", environment_repo)

    def test_first_create_verifies_bound_target_once_before_mutating(self) -> None:
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "args = sys.argv[1:]\n"
            "stdin = sys.stdin.read() if '--input' in args else None\n"
            "with pathlib.Path(os.environ['TEST_GH_LOG']).open('a') as log:\n"
            "    log.write(json.dumps([args, stdin and json.loads(stdin)]) + '\\n')\n"
            "if args == ['api', 'repos/example/project', '--hostname', 'github.com']:\n"
            "    print(os.environ['TEST_VIEW_RESPONSE'])\n"
            "elif args[:4] == ['api', 'repos/example/project/issues', '--method', 'POST']:\n"
            "    print(json.dumps({'number': 42, 'html_url': 'https://github.com/example/project/issues/42'}))\n"
            "else:\n"
            "    raise SystemExit(2)\n",
            encoding="utf-8",
        )
        make_executable(gh)
        log_file = self.root / "gh.log"
        with patch.dict(os.environ, {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "TEST_GH_LOG": str(log_file),
            "TEST_VIEW_RESPONSE": json.dumps({"full_name": "Example/Project"}),
        }):
            first = self.adapter.create_issue("First", "one")
            self.adapter.create_issue("Second", "two")
        self.assertEqual((42, "https://github.com/example/project/issues/42"), first)
        calls = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines()]
        create = ["api", "repos/example/project/issues", "--method", "POST", "--input", "-", "--hostname", "github.com"]
        self.assertEqual(
            [
                [["api", "repos/example/project", "--hostname", "github.com"], None],
                [create, {"title": "First", "body": "one"}],
                [create, {"title": "Second", "body": "two"}],
            ],
            calls,
        )

    def test_failed_target_check_never_creates_and_is_retried(self) -> None:
        verify = ["gh", "api", "repos/example/project", "--hostname", "github.com"]
        for response in ("{}", "[]", '{"full_name": 7}', '{"full_name": "upstream/project"}', "not-json"):
            with self.subTest(response=response):
                adapter = ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)
                result = subprocess.CompletedProcess([], 0, response, "")
                with patch("producer_adapter.subprocess.run", return_value=result) as run:
                    for _ in range(2):
                        with self.assertRaises(ProducerToolError):
                            adapter.create_issue("Unsafe", "body")
                self.assertEqual(2, run.call_count)
                self.assertTrue(all(call.args[0] == verify for call in run.call_args_list))
        adapter = ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)
        with patch("producer_adapter.subprocess.run", return_value=subprocess.CompletedProcess([], 1, "", "not reachable")) as run:
            with self.assertRaisesRegex(ProducerToolError, "not reachable"):
                adapter.create_issue("Unsafe", "body")
        run.assert_called_once()
        self.assertEqual(verify, run.call_args.args[0])

    def test_issue_mutations_send_rest_calls_with_json_bodies(self) -> None:
        ok = subprocess.CompletedProcess([], 0, "{}", "")
        prefix = "repos/example/project/issues/5"
        cases = [
            (lambda: self.adapter.add_label(5, "ready-for-agent"), f"{prefix}/labels", "POST", {"labels": ["ready-for-agent"]}),
            (lambda: self.adapter.remove_label(5, "needs info/x"), f"{prefix}/labels/needs%20info%2Fx", "DELETE", None),
            (lambda: self.adapter.edit_body(5, "new body"), prefix, "PATCH", {"body": "new body"}),
            (lambda: self.adapter.comment(5, "note"), f"{prefix}/comments", "POST", {"body": "note"}),
            (lambda: self.adapter.close_issue(5), prefix, "PATCH", {"state": "closed"}),
        ]
        for call, endpoint, method, body in cases:
            with self.subTest(endpoint=endpoint, method=method):
                with patch("producer_adapter.subprocess.run", return_value=ok) as run:
                    call()
                expected = ["gh", "api", endpoint, "--method", method]
                if body is not None:
                    expected.extend(["--input", "-"])
                self.assertEqual([*expected, "--hostname", "github.com"], run.call_args.args[0])
                sent = run.call_args.kwargs["input"]
                self.assertEqual(body, None if sent is None else json.loads(sent))

    def test_repository_binding_supports_https_ssh_and_unambiguous_remote(self) -> None:
        for remote_url in ("https://github.com/example/project.git", "git@github.com:example/project.git", "ssh://git@github.com/example/project.git"):
            with self.subTest(remote_url=remote_url):
                subprocess.run(["git", "-C", str(self.repo), "remote", "set-url", "origin", remote_url], check=True)
                adapter = ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)
                with patch("producer_adapter.subprocess.run", return_value=subprocess.CompletedProcess([], 0, "[]", "")) as run:
                    self.assertEqual((), adapter.issue_comments(3))
                self.assertEqual(
                    ["gh", "api", "repos/example/project/issues/3/comments?per_page=100", "--paginate", "--hostname", "github.com"],
                    run.call_args.args[0],
                )
        subprocess.run(["git", "-C", str(self.repo), "remote", "rename", "origin", "fork"], check=True)
        self.assertEqual("github.com/example/project", ProducerToolAdapter(self.repo, skill_dir=self.skill_dir).github_repository)
        subprocess.run(["git", "-C", str(self.repo), "remote", "add", "upstream", "https://github.com/upstream/project.git"], check=True)
        with self.assertRaisesRegex(ProducerContractError, "multiple remotes"):
            ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)

    def test_unresolvable_publication_target_is_rejected(self) -> None:
        subprocess.run(["git", "-C", str(self.repo), "remote", "set-url", "origin", str(self.root / "local.git")], check=True)
        with self.assertRaises(ProducerContractError):
            ProducerToolAdapter(self.repo, skill_dir=self.skill_dir)

    def test_repository_context_requires_a_git_remote(self) -> None:
        plain_directory = self.root / "plain"
        plain_directory.mkdir()

        with self.assertRaises(ProducerContractError):
            ProducerToolAdapter(plain_directory, skill_dir=self.skill_dir)

    def test_issue_queries_hide_github_json_behind_typed_snapshots(self) -> None:
        issue = {
            "number": 10,
            "title": "Existing Ticket",
            "body": "## Parent\n\n#1",
            "state": "open",
            "labels": [{"name": "ready-for-agent"}],
        }
        pull_request = {**issue, "number": 11, "pull_request": {"url": "x"}}
        with patch.object(self.adapter, "_api", return_value=json.dumps(issue)) as api:
            snapshot = self.adapter.view_issue(10)
        api.assert_called_once_with("GET", "repos/{owner}/{repo}/issues/10", None)
        # --paginate prints one array per page back to back.
        pages = json.dumps([issue, pull_request]) + json.dumps([{**issue, "number": 12, "body": None}])
        with patch.object(self.adapter, "_api", return_value=pages) as api:
            snapshots = self.adapter.list_issues()
        api.assert_called_once_with("GET", "repos/{owner}/{repo}/issues?state=all&per_page=100", paginate=True)

        self.assertEqual(10, snapshot.number)
        self.assertEqual("OPEN", snapshot.state)
        self.assertEqual(frozenset({"ready-for-agent"}), snapshot.labels)
        self.assertEqual([10, 12], [item.number for item in snapshots])
        self.assertEqual(snapshot, snapshots[0])
        self.assertEqual("", snapshots[1].body)

    def test_issue_queries_reject_malformed_github_schema(self) -> None:
        malformed = {
            "number": 10,
            "title": "Existing Ticket",
            "body": "body",
            "state": "open",
            "labels": ["ready-for-agent"],
        }

        with patch.object(self.adapter, "_api", return_value=json.dumps([malformed])):
            with self.assertRaises(ProducerToolError):
                self.adapter.list_issues()

    def test_exit_three_is_a_contract_error(self) -> None:
        command = self.write_script("contract_error.py", "raise SystemExit(3)\n")

        with self.assertRaises(ProducerContractError):
            self.adapter.run_json([sys.executable, str(command)], source="fixture")

    def test_other_exit_and_invalid_json_are_tool_errors(self) -> None:
        failed = self.write_script("tool_error.py", "raise SystemExit(1)\n")
        malformed = self.write_script("invalid_json.py", "print('not-json')\n")

        with self.assertRaises(ProducerToolError):
            self.adapter.run_json([sys.executable, str(failed)], source="fixture")
        with self.assertRaises(ProducerToolError):
            self.adapter.run_json([sys.executable, str(malformed)], source="fixture")

    def test_git_contract_fields_and_sha_have_one_typed_validator(self) -> None:
        invalid_payloads = (
            "{}",
            f'{{"branch": 1, "base_branch": "origin/main", "base_commit": "{BASE_COMMIT}"}}',
            '{"branch": "main", "base_branch": "origin/main", "base_commit": "short"}',
        )

        for index, payload in enumerate(invalid_payloads):
            with self.subTest(payload=payload):
                self.write_script("git_contract.py", f"print({payload!r})\n")
                with self.assertRaises(ProducerToolError):
                    self.adapter.validate_git_contract(f"body-{index}")

    def test_worktree_fields_and_sha_have_one_typed_validator(self) -> None:
        invalid_payloads = (
            "{}",
            f'{{"path": "/tmp/project", "branch": 1, "head": "{BASE_COMMIT}", "upstream": "origin/main"}}',
            '{"path": "/tmp/project", "branch": "main", "head": "short", "upstream": "origin/main"}',
        )

        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                self.write_script("provision_workspace.py", f"print({payload!r})\n")
                with self.assertRaises(ProducerToolError):
                    self.adapter.provision_workspace("body", expected_branch="main")


if __name__ == "__main__":
    unittest.main()

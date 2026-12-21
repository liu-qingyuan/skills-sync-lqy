from __future__ import annotations

import json
import os
import shutil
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
PUBLISHER = SKILL_DIR / "scripts" / "publish_spec_issue.py"
REAL_RALPH_SKILL_DIR = Path(__file__).resolve().parents[2] / "ralph-plan-lqy-en"
BASE_COMMIT = "02b192be4d60ed1f57f27231b7e1d0b31fb5eec2"


def spec_body() -> str:
    return textwrap.dedent(
        f"""
        ## Problem Statement

        Test spec.

        ## Solution

        Publish safely.

        ## User Stories

        1. As a maintainer, I want a validated spec, so that Ralph sees complete work.

        ## Implementation Decisions

        - Resolve the Git contract from the remote.

        ## Testing Decisions

        - Test the publisher command.

        ## Mermaid Gate

        No diagram needed. The test fixture does not change architecture or public interfaces.

        ## Out of Scope

        - Swift implementation.

        ## Further Notes

        None.

        ## Git

        - Branch: `main`
        - Base branch: `origin/main`
        - Base commit: `{BASE_COMMIT}`
        """
    ).strip()


class PublishSpecIssueCliTests(unittest.TestCase):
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
        self.outside = self.root / "outside"
        self.outside.mkdir()
        self.body_file = self.root / "spec.md"
        self.body_file.write_text(spec_body(), encoding="utf-8")
        self.log_file = self.root / "gh.log"
        self.provision_log = self.root / "provision.json"
        self.skill_dir = self.root / "ralph-plan-lqy-en"
        scripts_dir = self.skill_dir / "scripts"
        scripts_dir.mkdir(parents=True)
        for name in ("producer_adapter.py", "git_contract.py"):
            (scripts_dir / name).write_text(
                (REAL_RALPH_SKILL_DIR / "scripts" / name).read_text(encoding="utf-8"),
                encoding="utf-8",
            )
        provisioner = scripts_dir / "provision_workspace.py"
        provisioner.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, re, sys\n"
            "body = sys.stdin.read()\n"
            "pathlib.Path(os.environ['TEST_PROVISION_LOG']).write_text(json.dumps({"
            "'argv': sys.argv[1:], 'body': body, 'cwd': str(pathlib.Path.cwd())}))\n"
            "if os.environ.get('TEST_FAIL_PROVISION'):\n"
            "    print('PROVISION ERROR: requested failure', file=sys.stderr)\n"
            "    raise SystemExit(3)\n"
            "branch = re.search(r'- Branch: `([^`]+)`', body).group(1)\n"
            "json.dump({'branch': branch, 'path': ('C:/tmp/project-worktree' if os.name == 'nt' else '/tmp/project-worktree'), 'head': '"
            + BASE_COMMIT
            + "', 'upstream': 'origin/' + branch}, sys.stdout)\n",
            encoding="utf-8",
        )
        make_executable(provisioner)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "args = sys.argv[1:]\n"
            "stdin = json.loads(sys.stdin.read()) if '--input' in args else None\n"
            "log = pathlib.Path(os.environ['TEST_GH_LOG'])\n"
            "with log.open('a', encoding='utf-8') as handle:\n"
            "    handle.write(json.dumps({'argv': args, 'input': stdin, 'cwd': str(pathlib.Path.cwd())}) + '\\n')\n"
            "if args[:1] != ['api'] or args[-2:] != ['--hostname', 'github.com'] or not args[1].startswith('repos/example/project'):\n"
            "    print(f'wrong target: {args}', file=sys.stderr); raise SystemExit(2)\n"
            "if os.environ.get('GH_REPO') is not None:\n"
            "    print('GH_REPO leaked', file=sys.stderr); raise SystemExit(2)\n"
            "if args == ['api', 'repos/example/project', '--hostname', 'github.com']:\n"
            "    if os.environ.get('TEST_FAIL_REPO_VIEW'):\n"
            "        print('repo view unavailable', file=sys.stderr); raise SystemExit(1)\n"
            "    print(os.environ.get('TEST_VIEW_REPO_RESPONSE', '{\"full_name\": \"example/project\"}'))\n"
            "elif args[1:4] == ['repos/example/project/issues', '--method', 'POST']:\n"
            "    print(json.dumps({'number': 42, 'html_url': 'https://github.com/example/project/issues/42'}))\n"
            "elif args[1:] == ['repos/example/project/issues/42', '--hostname', 'github.com']:\n"
            "    body = pathlib.Path(os.environ['TEST_VIEW_BODY']).read_text(encoding='utf-8')\n"
            "    print(json.dumps({'number': 42, 'title': 'Spec: Test flow', 'body': body, 'state': 'open', 'labels': []}))\n"
            "elif args[1:4] == ['repos/example/project/issues/42/labels', '--method', 'POST']:\n"
            "    print('[]')\n"
            "else:\n"
            "    print(f'unexpected gh argv: {args}', file=sys.stderr)\n"
            "    raise SystemExit(2)\n",
            encoding="utf-8",
        )
        make_executable(gh)
        self.env = os.environ.copy()
        self.env["PATH"] = f"{bin_dir}{os.pathsep}{self.env['PATH']}"
        self.env["TEST_GH_LOG"] = str(self.log_file)
        self.env["TEST_VIEW_BODY"] = str(self.body_file)
        self.env["RALPH_PLAN_SKILL_DIR"] = str(self.skill_dir)
        self.env["TEST_PROVISION_LOG"] = str(self.provision_log)

    def publish(self, *, script: Path = PUBLISHER) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(script),
                "--repo",
                str(self.repo),
                "--title",
                "Spec: Test flow",
                "--body-file",
                os.path.relpath(self.body_file, self.outside),
            ],
            text=True, encoding="utf-8",
            capture_output=True,
            env=self.env,
            cwd=self.outside,
        )

    def test_installed_layout_finds_sibling_ralph_plan_without_override(self) -> None:
        installed = self.root / "to-spec-lqy-en" / "scripts" / PUBLISHER.name
        installed.parent.mkdir(parents=True)
        shutil.copy2(PUBLISHER, installed)
        del self.env["RALPH_PLAN_SKILL_DIR"]

        result = self.publish(script=installed)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def calls(self) -> list[list[str]]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)["argv"]
            for line in self.log_file.read_text(encoding="utf-8").splitlines()
        ]

    def operations(self) -> list[str]:
        names = {
            "repos/example/project": "repo",
            "repos/example/project/issues": "create",
            "repos/example/project/issues/42": "view",
            "repos/example/project/issues/42/labels": "label",
        }
        return [names[call[1]] for call in self.calls()]

    def inputs(self) -> list[object]:
        return [json.loads(line)["input"] for line in self.log_file.read_text(encoding="utf-8").splitlines()]

    def call_cwds(self) -> list[str]:
        if not self.log_file.exists():
            return []
        return [
            json.loads(line)["cwd"]
            for line in self.log_file.read_text(encoding="utf-8").splitlines()
        ]

    def test_ready_label_is_applied_only_after_create_and_readback_validation(self) -> None:
        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["repo", "create", "view", "label"], self.operations())
        self.assertEqual(["api", "repos/example/project", "--hostname", "github.com"], self.calls()[0])
        inputs = self.inputs()
        self.assertEqual({"title": "Spec: Test flow", "body": spec_body()}, inputs[1])
        self.assertEqual({"labels": ["ready-for-agent"]}, inputs[3])
        self.assertEqual([str(self.repo.resolve())] * 4, self.call_cwds())
        output = json.loads(result.stdout)
        self.assertEqual(42, output["number"])
        self.assertEqual(("C:/tmp/project-worktree" if os.name == "nt" else "/tmp/project-worktree"), output["workspace"]["path"])
        provision = json.loads(self.provision_log.read_text(encoding="utf-8"))
        self.assertEqual(str(self.repo.resolve()), provision["cwd"])
        self.assertIn("## Git", provision["body"])

    def test_invalid_contract_stops_before_creating_issue(self) -> None:
        self.body_file.write_text(f"{spec_body()}\n\n{spec_body()}", encoding="utf-8")

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual([], self.calls())
        self.assertFalse(self.provision_log.exists())

    def test_missing_mermaid_gate_stops_before_creating_issue(self) -> None:
        body = spec_body()
        start = body.index("## Mermaid Gate")
        end = body.index("## Out of Scope")
        self.body_file.write_text(body[:start] + body[end:], encoding="utf-8")

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("missing `## Mermaid Gate`", result.stderr)
        self.assertEqual([], self.calls())
        self.assertFalse(self.provision_log.exists())

    def test_provision_failure_stops_before_creating_issue(self) -> None:
        self.env["TEST_FAIL_PROVISION"] = "1"

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("requested failure", result.stderr)
        self.assertEqual([], self.calls())

    def test_failed_readback_validation_leaves_issue_without_ready_label(self) -> None:
        readback = self.root / "readback.md"
        readback.write_text(f"{spec_body()}\n\n## Notes\n\nChanged remotely.\n", encoding="utf-8")
        self.env["TEST_VIEW_BODY"] = str(readback)

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["repo", "create", "view"], self.operations())

    def test_repo_view_failure_or_mismatch_stops_before_create(self) -> None:
        for setting, response in (("TEST_FAIL_REPO_VIEW", "1"), ("TEST_VIEW_REPO_RESPONSE", '{"full_name":"upstream/project"}'), ("TEST_VIEW_REPO_RESPONSE", "{}")):
            with self.subTest(setting=setting, response=response):
                self.env[setting] = response
                result = self.publish()
                self.assertNotEqual(0, result.returncode)
                self.assertEqual(["repo"], self.operations())
                self.log_file.unlink()
                self.env.pop(setting)


if __name__ == "__main__":
    unittest.main()

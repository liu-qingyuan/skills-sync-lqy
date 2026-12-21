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
PUBLISHER = SKILL_DIR / "scripts" / "publish_ticket_set.py"
REAL_CONTRACT_VALIDATOR = (
    Path(__file__).resolve().parents[2]
    / "ralph-plan-lqy-en"
    / "scripts"
    / "git_contract.py"
)
BASE_COMMIT = "02b192be4d60ed1f57f27231b7e1d0b31fb5eec2"


def git_section(
    *,
    branch: str = "main",
    base_branch: str = "origin/main",
    base_commit: str = BASE_COMMIT,
) -> str:
    return textwrap.dedent(
        f"""
        ## Git

        - Branch: `{branch}`
        - Base branch: `{base_branch}`
        - Base commit: `{base_commit}`
        """
    ).strip()


def ticket_draft(name: str) -> str:
    return textwrap.dedent(
        f"""
        ## What to build

        Deliver {name}.

        ## Acceptance criteria

        - [ ] {name} works through the public command.

        ## Mermaid Gate

        No diagram is needed because this fixture does not change an interface.
        """
    ).strip()


def existing_ticket_body(*, contract: str | None = None) -> str:
    return (
        "## Parent\n\n"
        "#1\n\n"
        "## What to build\n\n"
        "Existing Ticket.\n\n"
        "## Acceptance criteria\n\n"
        "- [x] Existing behavior works.\n\n"
        "## Mermaid Gate\n\n"
        "No diagram was needed.\n\n"
        "## Blocked by\n\n"
        "- None — can start immediately\n\n"
        f"{git_section() if contract is None else contract}"
    )


class PublishTicketSetCliTests(unittest.TestCase):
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
        self.parent_body = self.root / "parent.md"
        self.parent_body.write_text(f"## Problem Statement\n\nTest parent.\n\n{git_section()}\n", encoding="utf-8")
        self.external_body = self.root / "external.md"
        self.external_body.write_text(f"## What to build\n\nExisting work.\n\n{git_section()}\n", encoding="utf-8")
        self.first_draft = self.root / "first.md"
        self.first_draft.write_text(ticket_draft("foundation"), encoding="utf-8")
        self.second_draft = self.root / "second.md"
        self.second_draft.write_text(ticket_draft("feature"), encoding="utf-8")
        self.manifest = self.root / "tickets.json"
        self.write_manifest()
        self.event_log = self.root / "events.log"
        self.issue_dir = self.root / "issues"
        self.issue_dir.mkdir()
        self.skill_dir = self.root / "ralph-plan-lqy-en"
        scripts_dir = self.skill_dir / "scripts"
        scripts_dir.mkdir(parents=True)
        (scripts_dir / "git_contract.py").write_text(
            REAL_CONTRACT_VALIDATOR.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        real_adapter = REAL_CONTRACT_VALIDATOR.with_name("producer_adapter.py")
        (scripts_dir / "producer_adapter.py").write_text(
            real_adapter.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        provisioner = scripts_dir / "provision_workspace.py"
        provisioner.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "log = pathlib.Path(os.environ['TEST_EVENT_LOG'])\n"
            "with log.open('a', encoding='utf-8') as handle:\n"
            "    handle.write('provision ' + json.dumps(sys.argv[1:]) + '\\n')\n"
            "if os.environ.get('TEST_FAIL_PROVISION'):\n"
            "    print('PROVISION ERROR: requested failure', file=sys.stderr)\n"
            "    raise SystemExit(3)\n"
            "if os.environ.get('TEST_MALFORMED_PROVISION'):\n"
            "    print('{}')\n"
            "    raise SystemExit(0)\n"
            "json.dump({'branch': 'main', 'path': ('C:/tmp/project' if os.name == 'nt' else '/tmp/project'), 'head': '"
            + BASE_COMMIT
            + "', 'upstream': 'origin/main'}, sys.stdout)\n",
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
            "if os.environ.get('GH_REPO') is not None:\n"
            "    print('GH_REPO leaked', file=sys.stderr); raise SystemExit(2)\n"
            "if args[:1] != ['api'] or args[-2:] != ['--hostname', 'github.com'] or not args[1].startswith('repos/example/project'):\n"
            "    print(f'wrong API target: {args}', file=sys.stderr); raise SystemExit(2)\n"
            "expected_repo = pathlib.Path(os.environ['TEST_EXPECTED_REPO']).resolve()\n"
            "if pathlib.Path.cwd().resolve() != expected_repo:\n"
            "    print(f'wrong gh cwd: {pathlib.Path.cwd()}', file=sys.stderr)\n"
            "    raise SystemExit(2)\n"
            "stdin = json.loads(sys.stdin.read()) if '--input' in args else None\n"
            "method = args[args.index('--method') + 1] if '--method' in args else 'GET'\n"
            "path = args[1].removeprefix('repos/example/project').split('/')[1:]\n"
            "number = int(path[1]) if len(path) > 1 and path[1].isdigit() else None\n"
            "if path == []: op = 'repo'\n"
            "elif path[0].startswith('issues?') and '--paginate' in args: op = 'list'\n"
            "elif path == ['issues'] and method == 'POST': op = 'create'\n"
            "elif len(path) == 2 and method == 'GET': op = 'view'\n"
            "elif path[2:] == ['labels'] and method == 'POST' and stdin == {'labels': ['ready-for-agent']}: op = 'label'\n"
            "elif path[2:] == ['labels', 'ready-for-agent'] and method == 'DELETE': op = 'unlabel'\n"
            "elif path[2:] == ['comments'] and method == 'POST': op = 'comment'\n"
            "elif len(path) == 2 and method == 'PATCH' and stdin == {'state': 'closed'}: op = 'close'\n"
            "else:\n"
            "    print(f'unexpected gh argv: {args}', file=sys.stderr); raise SystemExit(2)\n"
            "log = pathlib.Path(os.environ['TEST_EVENT_LOG'])\n"
            "with log.open('a', encoding='utf-8') as handle:\n"
            "    handle.write('gh ' + json.dumps({'op': op, 'number': number, 'argv': args, 'input': stdin}) + '\\n')\n"
            "issue_dir = pathlib.Path(os.environ['TEST_ISSUE_DIR'])\n"
            "labels_file = issue_dir / 'labels.json'\n"
            "labels = json.loads(labels_file.read_text(encoding='utf-8')) if labels_file.exists() else {}\n"
            "def issue_data(number):\n"
            "    if number == 1:\n"
            "        body = pathlib.Path(os.environ['TEST_PARENT_BODY']).read_text(encoding='utf-8')\n"
            "        title = os.environ.get('TEST_PARENT_TITLE', 'Spec: Parent')\n"
            "        return {'number': 1, 'title': title, 'body': body, "
            "'state': 'OPEN', 'labels': [{'name': 'ready-for-agent'}]}\n"
            "    if number == 99:\n"
            "        body = pathlib.Path(os.environ['TEST_EXTERNAL_BODY']).read_text(encoding='utf-8')\n"
            "        title = os.environ.get('TEST_EXTERNAL_TITLE', 'Existing blocker')\n"
            "        return {'number': 99, 'title': title, 'body': body, "
            "'state': 'OPEN', 'labels': [{'name': 'ready-for-agent'}]}\n"
            "    record = json.loads((issue_dir / f'{number}.json').read_text(encoding='utf-8'))\n"
            "    record['labels'] = [{'name': value} for value in labels.get(str(number), [])]\n"
            "    if os.environ.get('TEST_MUTATE_READBACK') == str(number):\n"
            "        record['body'] += '\\n\\n## Changed\\n\\nRemote mutation.\\n'\n"
            "    return record\n"
            "def rest(record):\n"
            "    return {**record, 'state': record['state'].lower()}\n"
            "if op == 'repo':\n"
            "    if os.environ.get('TEST_FAIL_REPO_VIEW'):\n"
            "        print('repo view unavailable', file=sys.stderr); raise SystemExit(1)\n"
            "    print(os.environ.get('TEST_VIEW_REPO_RESPONSE', '{\"full_name\": \"example/project\"}'))\n"
            "elif op == 'view':\n"
            "    print(json.dumps(rest(issue_data(number))))\n"
            "elif op == 'list':\n"
            "    records = [rest(issue_data(int(path.stem))) for path in sorted(issue_dir.glob('[0-9]*.json'))]\n"
            "    if os.environ.get('TEST_REVERSE_ISSUE_LIST'):\n"
            "        records.reverse()\n"
            "    print(json.dumps(records[:1]) + json.dumps(records[1:]))\n"
            "elif op == 'create':\n"
            "    existing = sorted(int(path.stem) for path in issue_dir.glob('[0-9]*.json'))\n"
            "    number = max([41, *existing]) + 1\n"
            "    if os.environ.get('TEST_FAIL_CREATE') == str(number):\n"
            "        print('requested create failure', file=sys.stderr)\n"
            "        raise SystemExit(1)\n"
            "    record = {'number': number, 'title': stdin['title'], 'body': stdin['body'], 'state': 'OPEN'}\n"
            "    (issue_dir / f'{number}.json').write_text(json.dumps(record))\n"
            "    print(json.dumps({'number': number, 'html_url': f'https://github.com/example/project/issues/{number}'}))\n"
            "elif op in ('label', 'unlabel'):\n"
            "    if op == 'label':\n"
            "        if os.environ.get('TEST_FAIL_LABEL') == str(number):\n"
            "            print('requested label failure', file=sys.stderr)\n"
            "            raise SystemExit(1)\n"
            "        labels[str(number)] = ['ready-for-agent']\n"
            "    else:\n"
            "        if os.environ.get('TEST_FAIL_REMOVE_LABEL') == str(number):\n"
            "            print('requested remove label failure', file=sys.stderr)\n"
            "            raise SystemExit(1)\n"
            "        labels[str(number)] = []\n"
            "    labels_file.write_text(json.dumps(labels))\n"
            "elif op == 'comment':\n"
            "    if os.environ.get('TEST_FAIL_COMMENT') == str(number):\n"
            "        print('requested comment failure', file=sys.stderr)\n"
            "        raise SystemExit(1)\n"
            "    if stdin != {'body': 'Ticket frontier fully verified and published.'}:\n"
            "        print(f'unexpected comment input: {stdin}', file=sys.stderr)\n"
            "        raise SystemExit(2)\n"
            "elif op == 'close':\n"
            "    record_path = issue_dir / f'{number}.json'\n"
            "    record = json.loads(record_path.read_text(encoding='utf-8'))\n"
            "    record['state'] = 'CLOSED'\n"
            "    record_path.write_text(json.dumps(record))\n",
            encoding="utf-8",
        )
        make_executable(gh)
        self.env = os.environ.copy()
        self.env["PATH"] = f"{bin_dir}{os.pathsep}{self.env['PATH']}"
        self.env["RALPH_PLAN_SKILL_DIR"] = str(self.skill_dir)
        self.env["TEST_EVENT_LOG"] = str(self.event_log)
        self.env["TEST_ISSUE_DIR"] = str(self.issue_dir)
        self.env["TEST_PARENT_BODY"] = str(self.parent_body)
        self.env["TEST_EXTERNAL_BODY"] = str(self.external_body)
        self.env["TEST_EXPECTED_REPO"] = str(self.repo)

    def write_manifest(self, *, second_blockers: list[str] | None = None) -> None:
        self.manifest.write_text(
            json.dumps(
                {
                    "tickets": [
                        {
                            "id": "foundation",
                            "title": "Build foundation",
                            "body_file": self.first_draft.name,
                            "blocked_by": [],
                        },
                        {
                            "id": "feature",
                            "title": "Build feature",
                            "body_file": self.second_draft.name,
                            "blocked_by": ["foundation"] if second_blockers is None else second_blockers,
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )

    def publish(self, *extra_args: str, script: Path = PUBLISHER) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(script),
                "--repo",
                str(self.repo),
                "--parent",
                "1",
                "--manifest",
                str(self.manifest),
                *extra_args,
            ],
            text=True, encoding="utf-8",
            capture_output=True,
            env=self.env,
            cwd=self.outside,
        )

    def test_installed_layout_finds_sibling_ralph_plan_without_override(self) -> None:
        installed = self.root / "to-tickets-lqy-en" / "scripts" / PUBLISHER.name
        installed.parent.mkdir(parents=True)
        shutil.copy2(PUBLISHER, installed)
        del self.env["RALPH_PLAN_SKILL_DIR"]

        result = self.publish(script=installed)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def events(self) -> list[str]:
        return self.event_log.read_text(encoding="utf-8").splitlines() if self.event_log.exists() else []

    def issue(self, number: int) -> dict[str, object]:
        return json.loads((self.issue_dir / f"{number}.json").read_text(encoding="utf-8"))

    def labels(self) -> dict[str, list[str]]:
        path = self.issue_dir / "labels.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def write_existing_issue(
        self,
        number: int,
        *,
        body: str | None = None,
        labels: list[str] | None = None,
        state: str = "OPEN",
    ) -> None:
        (self.issue_dir / f"{number}.json").write_text(
            json.dumps(
                {
                    "number": number,
                    "title": f"Existing Ticket {number}",
                    "body": existing_ticket_body() if body is None else body,
                    "state": state,
                }
            ),
            encoding="utf-8",
        )
        if labels:
            current = self.labels()
            current[str(number)] = labels
            (self.issue_dir / "labels.json").write_text(json.dumps(current), encoding="utf-8")

    def test_provisions_then_publishes_and_validates_the_complete_set_before_labeling(self) -> None:
        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        events = self.events()
        operations = [
            "provision" if event.startswith("provision ") else json.loads(event[3:])["op"]
            for event in events
        ]
        self.assertEqual(
            [
                "view",
                "list",
                "provision",
                "repo",
                "create",
                "create",
                "create",
                "view",
                "view",
                "view",
                "label",
                "label",
                "view",
                "view",
                "comment",
                "close",
            ],
            operations,
        )
        gate_body = str(self.issue(42)["body"])
        first_body = str(self.issue(43)["body"])
        second_body = str(self.issue(44)["body"])
        self.assertIn("## Blocked by\n\n- None — can start immediately", gate_body)
        self.assertIn("## Parent\n\nSpec: Parent — #1", first_body)
        self.assertIn("## Blocked by\n\n- #42", first_body)
        self.assertIn("## Blocked by\n\n- #42\n- #43", second_body)
        self.assertTrue(first_body.rstrip().endswith(git_section()))
        self.assertTrue(second_body.rstrip().endswith(git_section()))
        comment, close = [
            json.loads(event[3:]) for event in events
            if event.startswith("gh ") and json.loads(event[3:])["op"] in {"comment", "close"}
        ]
        endpoint = "repos/example/project/issues/42"
        tail = ["--input", "-", "--hostname", "github.com"]
        self.assertEqual(["api", f"{endpoint}/comments", "--method", "POST", *tail], comment["argv"])
        self.assertEqual({"body": "Ticket frontier fully verified and published."}, comment["input"])
        self.assertEqual(["api", endpoint, "--method", "PATCH", *tail], close["argv"])
        self.assertEqual(
            ["api", "repos/example/project", "--hostname", "github.com"],
            next(json.loads(event[3:])["argv"] for event in events if event.startswith("gh ") and json.loads(event[3:])["op"] == "repo"),
        )
        self.assertEqual("CLOSED", self.issue(42)["state"])
        self.assertEqual({"43": ["ready-for-agent"], "44": ["ready-for-agent"]}, self.labels())
        output = json.loads(result.stdout)
        self.assertEqual(42, output["publication_gate"])
        self.assertEqual([43, 44], [ticket["number"] for ticket in output["tickets"]])

    def test_published_gate_and_tickets_show_fetched_parent_title_and_reference(self) -> None:
        self.env["TEST_PARENT_TITLE"] = "Spec: Renamed Parent"

        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        for number in (42, 43, 44):
            self.assertIn("## Parent\n\nSpec: Renamed Parent — #1\n\n", str(self.issue(number)["body"]))

    def test_invalid_parent_contract_stops_before_provisioning_or_creation(self) -> None:
        self.parent_body.write_text(f"{git_section()}\n\n{git_section()}\n", encoding="utf-8")

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["view"], [json.loads(event[3:])["op"] for event in self.events()])

    def test_missing_mermaid_gate_stops_before_provisioning_or_creation(self) -> None:
        self.second_draft.write_text(
            "## What to build\n\nIncomplete.\n\n"
            "## Acceptance criteria\n\n- [ ] Still incomplete.\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("missing `## Mermaid Gate`", result.stderr)
        self.assertEqual(["view"], [json.loads(event[3:])["op"] for event in self.events()])

    def test_cross_branch_external_blocker_is_rejected_before_provisioning(self) -> None:
        self.write_manifest(second_blockers=["#99"])
        self.external_body.write_text(
            f"## What to build\n\nOther branch.\n\n{git_section(branch='feature/other')}\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("branch `feature/other` does not match parent branch `main`", result.stderr)
        self.assertEqual(["view", "list", "view"], [json.loads(event[3:])["op"] for event in self.events()])

    def test_same_branch_external_blocker_with_different_base_is_allowed(self) -> None:
        self.write_manifest(second_blockers=["#99"])
        self.external_body.write_text(
            "## Parent\n\n#77\n\n"
            "## What to build\n\nOther spec on the same branch.\n\n"
            f"{git_section(base_branch='origin/release', base_commit='1' * 40)}\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("## Blocked by\n\n- #42\n- #99", str(self.issue(44)["body"]))

    def test_external_parent_spec_is_not_accepted_as_a_ticket_blocker(self) -> None:
        self.write_manifest(second_blockers=["#99"])
        self.env["TEST_EXTERNAL_TITLE"] = "Spec: Other work"

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("blocker #99 must be a concrete Ticket, not a parent spec", result.stderr)
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_malformed_external_blocker_contract_is_a_contract_error(self) -> None:
        self.write_manifest(second_blockers=["#99"])
        self.external_body.write_text("## Git\n\n- Branch: `main`\n", encoding="utf-8")

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("blocker #99 has an invalid Git contract", result.stderr)
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_matching_ready_child_freezes_contract_and_allows_incremental_publication(self) -> None:
        self.write_existing_issue(10, labels=["ready-for-agent"])
        existing_before = self.issue(10)

        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("list", [json.loads(event[3:])["op"] for event in self.events() if event.startswith("gh ")])
        self.assertEqual(existing_before, self.issue(10))
        mutations = [
            json.loads(event[3:])
            for event in self.events()
            if event.startswith("gh ") and json.loads(event[3:])["op"] in {"label", "unlabel", "close"}
        ]
        self.assertNotIn(10, [args["number"] for args in mutations])

    def test_titled_ready_child_freezes_contract_even_after_parent_title_changes(self) -> None:
        self.env["TEST_PARENT_TITLE"] = "Spec: New title"
        self.write_existing_issue(
            10,
            body=existing_ticket_body().replace("## Parent\n\n#1", "## Parent\n\nSpec: Old title — #1"),
            labels=["ready-for-agent"],
        )
        self.parent_body.write_text(
            f"## Problem Statement\n\nEdited parent.\n\n{git_section(base_commit='2' * 40)}\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("parent issue #1 Git contract drifted", result.stderr)
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_false_parent_references_do_not_freeze_an_unrelated_ready_child(self) -> None:
        self.parent_body.write_text(
            f"## Problem Statement\n\nEdited parent.\n\n{git_section(base_commit='2' * 40)}\n",
            encoding="utf-8",
        )
        false_bodies = (
            "## Parent\n\nSpec: Other — #10\n\n## What to build\n\nMention #1 here.",
            "## What to build\n\nMention #1 here.",
            "## Parent\n\nSpec: Old — #1 extra\n\n## What to build\n\nExisting.",
            "## Parent\n\nSpec: Old — #1\n\n## Parent\n\n#1\n\n## What to build\n\nExisting.",
        )
        for body in false_bodies:
            with self.subTest(body=body):
                self.write_existing_issue(10, body=f"{body}\n\n{git_section()}\n", labels=["ready-for-agent"])
                result = self.publish()
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_first_publication_uses_current_parent_contract_without_ready_children(self) -> None:
        result = self.publish()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertTrue(str(self.issue(43)["body"]).rstrip().endswith(git_section()))

    def test_parent_and_ready_child_cannot_drift_past_the_existing_frontier_anchor(self) -> None:
        self.write_existing_issue(9)
        drifted_contract = git_section(base_commit="2" * 40)
        self.write_existing_issue(
            10,
            body=existing_ticket_body(contract=drifted_contract),
            labels=["ready-for-agent"],
        )
        self.parent_body.write_text(
            f"## Problem Statement\n\nEdited parent.\n\n{drifted_contract}\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "child issue #9 Git contract does not match frozen contract from child #10",
            result.stderr,
        )
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_issue_list_order_does_not_change_the_earliest_frontier_anchor(self) -> None:
        self.write_existing_issue(10, labels=["ready-for-agent"])
        split_contract = git_section(base_commit="3" * 40)
        self.write_existing_issue(
            11,
            body=existing_ticket_body(contract=split_contract),
            labels=["ready-for-agent"],
        )
        self.env["TEST_REVERSE_ISSUE_LIST"] = "1"

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn(
            "child issue #11 Git contract does not match frozen contract from child #10",
            result.stderr,
        )

    def test_parent_contract_drift_stops_before_provisioning_or_creation(self) -> None:
        self.write_existing_issue(10, labels=["ready-for-agent"])
        self.parent_body.write_text(
            f"## Problem Statement\n\nEdited parent.\n\n{git_section(base_commit='2' * 40)}\n",
            encoding="utf-8",
        )

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("parent issue #1 Git contract drifted", result.stderr)
        self.assertNotIn(
            "provision",
            [event.split(" ", 1)[0] for event in self.events()],
        )
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_existing_child_contract_split_stops_before_provisioning_or_creation(self) -> None:
        self.write_existing_issue(10, labels=["ready-for-agent"])
        split_contract = git_section(base_branch="origin/other", base_commit="3" * 40)
        self.write_existing_issue(11, body=existing_ticket_body(contract=split_contract))

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("child issue #11 Git contract does not match frozen contract", result.stderr)
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_malformed_existing_child_contract_is_a_contract_error(self) -> None:
        self.write_existing_issue(10, labels=["ready-for-agent"])
        malformed = existing_ticket_body(contract="## Git\n\n- Branch: `main`")
        self.write_existing_issue(11, body=malformed)

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("child issue #11 has an invalid Git contract", result.stderr)
        self.assertFalse((self.issue_dir / "42.json").exists())

    def test_provision_failure_does_not_create_tickets(self) -> None:
        self.env["TEST_FAIL_PROVISION"] = "1"

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            ["view", "list", "provision"],
            [json.loads(event[3:])["op"] if event.startswith("gh ") else "provision" for event in self.events()],
        )

    def test_malformed_provision_result_stops_before_creating_issues(self) -> None:
        self.env["TEST_MALFORMED_PROVISION"] = "1"

        result = self.publish()

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("incomplete", result.stderr)
        self.assertEqual(
            ["view", "list", "provision"],
            [json.loads(event[3:])["op"] if event.startswith("gh ") else "provision" for event in self.events()],
        )

    def test_explicit_old_base_choice_is_forwarded_to_the_provisioner(self) -> None:
        result = self.publish("--allow-base-drift")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        provision_event = next(event for event in self.events() if event.startswith("provision "))
        self.assertIn("--allow-base-drift", json.loads(provision_event.removeprefix("provision ")))

    def test_repo_view_failure_or_mismatch_stops_before_any_create(self) -> None:
        for setting, response in (("TEST_FAIL_REPO_VIEW", "1"), ("TEST_VIEW_REPO_RESPONSE", '{"full_name":"upstream/project"}'), ("TEST_VIEW_REPO_RESPONSE", "{}")):
            with self.subTest(setting=setting, response=response):
                self.env[setting] = response
                result = self.publish()
                self.assertNotEqual(0, result.returncode)
                gh_calls = [json.loads(event[3:]) for event in self.events() if event.startswith("gh ")]
                self.assertEqual(["view", "list", "repo"], [call["op"] for call in gh_calls])
                self.assertFalse(any(self.issue_dir.glob('[0-9]*.json')))
                self.event_log.unlink()
                self.env.pop(setting)

    def test_partial_create_failure_leaves_every_created_ticket_unlabeled(self) -> None:
        self.env["TEST_FAIL_CREATE"] = "44"

        result = self.publish()

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertTrue((self.issue_dir / "42.json").exists())
        self.assertTrue((self.issue_dir / "43.json").exists())
        self.assertFalse((self.issue_dir / "44.json").exists())
        self.assertEqual("OPEN", self.issue(42)["state"])
        self.assertEqual({}, self.labels())
        self.assertNotIn("label", [json.loads(event[3:])["op"] for event in self.events() if event.startswith("gh ")])

    def test_failed_readback_validation_leaves_the_set_unlabeled(self) -> None:
        self.env["TEST_MUTATE_READBACK"] = "44"

        result = self.publish()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertEqual({}, self.labels())
        self.assertNotIn("label", [json.loads(event[3:])["op"] for event in self.events() if event.startswith("gh ")])

    def test_comment_failure_keeps_gate_open_and_does_not_report_success(self) -> None:
        self.env["TEST_FAIL_COMMENT"] = "42"

        result = self.publish()

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("requested comment failure", result.stderr)
        self.assertEqual("OPEN", self.issue(42)["state"])
        self.assertEqual({"43": ["ready-for-agent"], "44": ["ready-for-agent"]}, self.labels())
        operations = [json.loads(event[3:]) for event in self.events() if event.startswith("gh ")]
        self.assertEqual("comment", operations[-1]["op"])
        self.assertNotIn("close", [args["op"] for args in operations])

    def test_label_and_rollback_failure_remains_blocked_by_the_publication_gate(self) -> None:
        self.env["TEST_FAIL_LABEL"] = "43"
        self.env["TEST_FAIL_REMOVE_LABEL"] = "44"

        result = self.publish()

        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["ready-for-agent"], self.labels().get("44", []))
        self.assertEqual("OPEN", self.issue(42)["state"])
        self.assertIn("## Blocked by\n\n- #42", str(self.issue(43)["body"]))
        self.assertIn("## Blocked by\n\n- #42", str(self.issue(44)["body"]))


if __name__ == "__main__":
    unittest.main()

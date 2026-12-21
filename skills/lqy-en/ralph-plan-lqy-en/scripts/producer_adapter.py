#!/usr/bin/env python3
"""Repository-bound command adapter shared by Ralph-ready issue producers."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit


FULL_SHA_PATTERN = re.compile(r"^[0-9a-fA-F]{40}$")


class ProducerContractError(ValueError):
    """Raised when the requested publication violates a persistent contract."""


class ProducerToolError(OSError):
    """Raised when an external command or its output protocol is unusable."""


@dataclass(frozen=True)
class GitContract:
    branch: str
    base_branch: str
    base_commit: str


@dataclass(frozen=True)
class IssueSnapshot:
    number: int
    title: str
    body: str
    state: str
    labels: frozenset[str]


@dataclass(frozen=True)
class WorktreeResult:
    path: str
    branch: str
    head: str
    upstream: str


class ProducerToolAdapter:
    """Hide repository context, command execution, and JSON protocol validation."""

    def __init__(self, repository: Path, *, skill_dir: Path) -> None:
        resolved = repository.expanduser().resolve()
        if not resolved.is_dir():
            raise ProducerContractError(f"target repository is not a directory: {resolved}")
        repository_result = subprocess.run(
            ["git", "-C", str(resolved), "rev-parse", "--show-toplevel"],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if repository_result.returncode != 0:
            raise ProducerContractError(f"target repository is not a Git repository: {resolved}")
        repository_root = Path(repository_result.stdout.strip()).resolve()
        remote_result = subprocess.run(
            ["git", "-C", str(repository_root), "remote"],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if remote_result.returncode != 0:
            detail = remote_result.stderr.strip() or remote_result.stdout.strip()
            raise ProducerToolError(f"cannot inspect target repository remotes: {detail or 'git remote failed'}")
        remotes = remote_result.stdout.splitlines()
        if not remotes:
            raise ProducerContractError(f"target repository has no configured remote: {repository_root}")
        if "origin" in remotes:
            remote = "origin"
        elif len(remotes) == 1:
            remote = remotes[0]
        else:
            raise ProducerContractError("multiple remotes require an origin remote to bind GitHub publication")
        remote_url = self._remote_url(repository_root, remote)
        if remote_url is None:
            raise ProducerContractError(f"target repository has no resolvable remote: {repository_root}")
        self.github_repository = self._github_repository(remote_url)
        self._verified_repository = False
        self.repository = repository_root
        self.skill_dir = skill_dir.expanduser().resolve()

    def run(
        self,
        command: list[str],
        *,
        input_text: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            command,
            cwd=self.repository,
            input=input_text,
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def run_json(
        self,
        command: list[str],
        *,
        source: str,
        input_text: str | None = None,
    ) -> dict[str, Any]:
        result = self.run(command, input_text=input_text)
        if result.returncode == 3:
            detail = result.stderr.strip() or result.stdout.strip() or f"{source} failed"
            raise ProducerContractError(detail)
        if result.returncode != 0:
            detail = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
            raise ProducerToolError(f"{source} failed: {detail}")
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise ProducerToolError(f"{source} returned invalid JSON") from exc
        if not isinstance(payload, dict):
            raise ProducerToolError(f"{source} returned a non-object JSON value")
        return payload

    def create_issue(self, title: str, body: str) -> tuple[int, str]:
        """Create an issue and return its number and URL."""
        if not self._verified_repository:
            source = "gh api repos/{owner}/{repo}"
            payload = self._api_json("GET", "repos/{owner}/{repo}", source=source)
            if not isinstance(payload, dict):
                raise ProducerToolError(f"{source} returned a non-object JSON value")
            actual = self._strings(payload, ("full_name",), source=source)["full_name"]
            expected = self.github_repository.split("/", 1)[1]
            if actual.casefold() != expected.casefold():
                raise ProducerToolError(
                    f"{source} target mismatch: expected {expected}, got {actual}"
                )
            self._verified_repository = True
        source = "gh api POST issues"
        payload = self._api_json(
            "POST", "repos/{owner}/{repo}/issues", {"title": title, "body": body}, source=source
        )
        number = payload.get("number") if isinstance(payload, dict) else None
        url = payload.get("html_url") if isinstance(payload, dict) else None
        if not isinstance(number, int) or isinstance(number, bool) or not isinstance(url, str):
            raise ProducerToolError(f"{source} returned an unexpected issue: {payload!r}")
        return number, url

    def view_issue(self, number: int) -> IssueSnapshot:
        source = f"gh api issues/{number}"
        payload = self._api_json("GET", f"repos/{{owner}}/{{repo}}/issues/{number}", source=source)
        return self._issue_snapshot(payload, source=source)

    def list_issues(self) -> tuple[IssueSnapshot, ...]:
        """Every issue in the repository, any state; pull requests are excluded."""
        source = "gh api issues list"
        output = self._api("GET", "repos/{owner}/{repo}/issues?state=all&per_page=100", paginate=True)
        payload = self._paginated_items(output, source=source)
        return tuple(
            self._issue_snapshot(item, source=f"{source} entry {index}")
            for index, item in enumerate(payload, start=1)
            if not (isinstance(item, dict) and "pull_request" in item)
        )

    def is_pull_request(self, number: int) -> bool:
        source = f"gh api issues/{number}"
        payload = self._api_json("GET", f"repos/{{owner}}/{{repo}}/issues/{number}", source=source)
        if not isinstance(payload, dict):
            raise ProducerToolError(f"{source} returned a non-object JSON value")
        return "pull_request" in payload

    def issue_body(self, number: int) -> str:
        return self.view_issue(number).body

    def issue_comments(self, number: int) -> tuple[str, ...]:
        source = f"gh api issues/{number}/comments"
        output = self._api(
            "GET", f"repos/{{owner}}/{{repo}}/issues/{number}/comments?per_page=100", paginate=True
        )
        comments = self._paginated_items(output, source=source)
        if not all(isinstance(comment, dict) and isinstance(comment.get("body"), str) for comment in comments):
            raise ProducerToolError(f"{source} returned invalid comments")
        return tuple(comment["body"] for comment in comments)

    def add_label(self, number: int, label: str) -> None:
        self._api("POST", f"repos/{{owner}}/{{repo}}/issues/{number}/labels", {"labels": [label]})

    def remove_label(self, number: int, label: str) -> None:
        self._api("DELETE", f"repos/{{owner}}/{{repo}}/issues/{number}/labels/{quote(label, safe='')}")

    def edit_body(self, number: int, body: str) -> None:
        self._api("PATCH", f"repos/{{owner}}/{{repo}}/issues/{number}", {"body": body})

    def comment(self, number: int, body: str) -> None:
        self._api("POST", f"repos/{{owner}}/{{repo}}/issues/{number}/comments", {"body": body})

    def close_issue(self, number: int) -> None:
        self._api("PATCH", f"repos/{{owner}}/{{repo}}/issues/{number}", {"state": "closed"})

    def _api(
        self,
        method: str,
        endpoint: str,
        body: dict[str, Any] | None = None,
        *,
        paginate: bool = False,
    ) -> str:
        """Run one `gh api` REST call against the bound repository and return stdout."""
        host, owner, repo = self.github_repository.split("/")
        endpoint = endpoint.replace("{owner}", owner).replace("{repo}", repo)
        command = ["gh", "api", endpoint]
        if method != "GET":
            command.extend(["--method", method])
        if body is not None:
            command.extend(["--input", "-"])
        if paginate:
            command.append("--paginate")
        command.extend(["--hostname", host])
        environment = os.environ.copy()
        environment.pop("GH_REPO", None)
        result = subprocess.run(
            command,
            cwd=self.repository,
            env=environment,
            input=None if body is None else json.dumps(body),
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            detail = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
            raise ProducerToolError(f"gh api {method} {endpoint} failed: {detail}")
        return result.stdout

    def _api_json(
        self,
        method: str,
        endpoint: str,
        body: dict[str, Any] | None = None,
        *,
        source: str,
    ) -> Any:
        output = self._api(method, endpoint, body)
        try:
            return json.loads(output)
        except json.JSONDecodeError as exc:
            raise ProducerToolError(f"{source} returned invalid JSON") from exc

    @staticmethod
    def _paginated_items(output: str, *, source: str) -> list[Any]:
        """`gh api --paginate` prints one JSON array per page back to back."""
        decoder = json.JSONDecoder()
        items: list[Any] = []
        position = 0
        try:
            while True:
                while position < len(output) and output[position].isspace():
                    position += 1
                if position == len(output):
                    return items
                page, position = decoder.raw_decode(output, position)
                if not isinstance(page, list):
                    raise ProducerToolError(f"{source} returned a non-array JSON value")
                items.extend(page)
        except json.JSONDecodeError as exc:
            raise ProducerToolError(f"{source} returned invalid JSON") from exc

    @staticmethod
    def _github_repository(remote_url: str) -> str:
        if "://" not in remote_url:
            scp = re.fullmatch(r"(?:[^/@:]+@)?([^/:]+):(.+)", remote_url)
            if scp is None:
                raise ProducerContractError("publication remote must identify a GitHub host and owner/repository")
            remote_url = f"ssh://{scp.group(1)}/{scp.group(2)}"
        parsed = urlsplit(remote_url)
        path = parsed.path.strip("/").removesuffix(".git")
        if (parsed.scheme not in {"https", "http", "ssh", "git"} or not parsed.hostname
                or re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", path) is None
                or any(part in {".", ".."} for part in path.split("/"))):
            raise ProducerContractError("publication remote must identify a GitHub host and owner/repository")
        return f"{parsed.hostname}/{path}"

    @staticmethod
    def _remote_url(repository: Path, remote: str) -> str | None:
        result = subprocess.run(
            ["git", "-C", str(repository), "remote", "get-url", remote],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip() or None

    def shared_script(self, name: str) -> Path:
        script = self.skill_dir / "scripts" / name
        if not script.is_file():
            raise ProducerContractError(f"required ralph-plan-lqy-en script is not installed: {script}")
        return script

    def validate_git_contract(self, body: str) -> GitContract:
        source = "shared Git contract validator"
        payload = self.run_json(
            [sys.executable, str(self.shared_script("git_contract.py")), "--require-unique"],
            source=source,
            input_text=body,
        )
        return self._git_contract(payload, source=source)

    def resolve_git_contract(
        self,
        branch: str | None,
        base_branch: str | None,
    ) -> GitContract:
        source = "shared Git contract resolver"
        command = [
            sys.executable,
            str(self.shared_script("resolve_spec_git.py")),
            "--repo",
            str(self.repository),
        ]
        if branch is not None:
            command.extend(["--branch", branch])
        if base_branch is not None:
            command.extend(["--base-branch", base_branch])
        return self._git_contract(self.run_json(command, source=source), source=source)

    def provision_workspace(
        self,
        body: str,
        *,
        expected_branch: str,
        allow_base_drift: bool = False,
    ) -> WorktreeResult:
        source = "workspace provisioner"
        command = [
            sys.executable,
            str(self.shared_script("provision_workspace.py")),
            "--repo",
            str(self.repository),
        ]
        if allow_base_drift:
            command.append("--allow-base-drift")
        payload = self.run_json(command, source=source, input_text=body)
        fields = self._strings(payload, ("path", "branch", "head", "upstream"), source=source)
        if fields["branch"] != expected_branch:
            raise ProducerToolError(
                f"{source} returned branch `{fields['branch']}`, expected `{expected_branch}`"
            )
        if not Path(fields["path"]).is_absolute():
            raise ProducerToolError(f"{source} returned a non-absolute worktree path")
        if FULL_SHA_PATTERN.fullmatch(fields["head"]) is None:
            raise ProducerToolError(f"{source} returned an invalid HEAD commit")
        return WorktreeResult(**fields)

    def _git_contract(self, payload: dict[str, Any], *, source: str) -> GitContract:
        fields = self._strings(payload, ("branch", "base_branch", "base_commit"), source=source)
        if FULL_SHA_PATTERN.fullmatch(fields["base_commit"]) is None:
            raise ProducerToolError(f"{source} returned an invalid base commit")
        return GitContract(**fields)

    @staticmethod
    def _issue_snapshot(payload: Any, *, source: str) -> IssueSnapshot:
        if not isinstance(payload, dict):
            raise ProducerToolError(f"{source} is not an object")
        number = payload.get("number")
        title = payload.get("title")
        body = payload.get("body") or ""  # REST returns null for an empty body.
        state = payload.get("state")
        labels = payload.get("labels")
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            raise ProducerToolError(f"{source} returned an invalid issue number")
        if not all(isinstance(value, str) for value in (title, body, state)):
            raise ProducerToolError(f"{source} returned invalid issue fields")
        if not isinstance(labels, list) or not all(
            isinstance(label, dict) and isinstance(label.get("name"), str) and label["name"]
            for label in labels
        ):
            raise ProducerToolError(f"{source} returned invalid issue labels")
        return IssueSnapshot(
            number=number,
            title=title,
            body=body,
            state=state.upper(),  # REST uses open/closed; callers compare OPEN/CLOSED.
            labels=frozenset(label["name"] for label in labels),
        )

    @staticmethod
    def _strings(
        payload: dict[str, Any],
        names: tuple[str, ...],
        *,
        source: str,
    ) -> dict[str, str]:
        missing = [name for name in names if name not in payload]
        if missing:
            raise ProducerToolError(f"{source} returned incomplete JSON; missing: {', '.join(missing)}")
        if not all(isinstance(payload[name], str) and payload[name] for name in names):
            raise ProducerToolError(f"{source} returned invalid field types")
        return {name: payload[name] for name in names}

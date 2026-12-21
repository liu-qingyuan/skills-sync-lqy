#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


def symlinks_supported() -> bool:
    with tempfile.TemporaryDirectory() as probe:
        try:
            (Path(probe) / "link").symlink_to("target")
        except OSError:
            return False
    return True


NEEDS_SYMLINKS = unittest.skipUnless(symlinks_supported(), "creating symlinks needs Windows Developer Mode or admin rights")


SKILL_ROOT = Path(__file__).resolve().parents[1]
PROVISIONER = SKILL_ROOT / "scripts" / "provision_workspace.py"
LOCKED_RUNNER = SKILL_ROOT / "scripts" / "run_locked_ralph.py"


def run(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(
        args,
        cwd=cwd,
        check=True,
        text=True, encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.strip()


class GitRepoFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.remote = self.root / "origin.git"
        self.repo = self.root / "project"

        run("git", "init", "--bare", "--initial-branch=main", str(self.remote))
        run("git", "clone", str(self.remote), str(self.repo))
        run("git", "config", "user.name", "Test User", cwd=self.repo)
        run("git", "config", "user.email", "test@example.com", cwd=self.repo)
        (self.repo / ".gitignore").write_text(".ralph/\n.codex/\n", encoding="utf-8")
        run("git", "add", ".gitignore", cwd=self.repo)
        run("git", "commit", "-m", "initial", cwd=self.repo)
        run("git", "push", "-u", "origin", "main", cwd=self.repo)
        self.base_commit = run("git", "rev-parse", "HEAD", cwd=self.repo)

    def contract_body(self, *, branch: str = "main") -> str:
        return (
            "## Git\n\n"
            f"- Branch: `{branch}`\n"
            "- Base branch: `origin/main`\n"
            f"- Base commit: `{self.base_commit}`\n"
        )

    def provision(
        self,
        *,
        branch: str = "main",
        allow_base_drift: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(PROVISIONER), "--repo", str(self.repo)]
        if allow_base_drift:
            command.append("--allow-base-drift")
        return subprocess.run(
            command,
            input=self.contract_body(branch=branch),
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )


class WorkspaceProvisionerCliTests(GitRepoFixture):

    def test_default_branch_reuses_primary_worktree(self) -> None:
        result = self.provision()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            {
                "branch": "main",
                "head": self.base_commit,
                "path": str(self.repo.resolve()),
                "upstream": "origin/main",
            },
            json.loads(result.stdout),
        )
        worktrees = run("git", "worktree", "list", "--porcelain", cwd=self.repo)
        self.assertEqual(1, worktrees.count("worktree "))

    def test_default_branch_is_not_created_as_a_sibling_worktree(self) -> None:
        run("git", "switch", "-c", "maintenance", cwd=self.repo)

        result = self.provision()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("default branch `main` is not attached to the primary worktree", result.stderr)
        self.assertFalse((self.root / "project-main").exists())

    def test_missing_branch_creates_deterministic_worktree_and_upstream(self) -> None:
        result = self.provision(branch="feature/alpha")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        expected_path = (self.root / "project-feature-alpha").resolve()
        self.assertEqual(
            {
                "branch": "feature/alpha",
                "head": self.base_commit,
                "path": str(expected_path),
                "upstream": "origin/feature/alpha",
            },
            json.loads(result.stdout),
        )
        self.assertEqual("feature/alpha", run("git", "branch", "--show-current", cwd=expected_path))
        self.assertEqual(
            self.base_commit,
            run("git", "ls-remote", "--heads", str(self.remote), "refs/heads/feature/alpha").split()[0],
        )

    def test_linked_worktree_inherits_repository_config_and_local_excludes(self) -> None:
        exclude = Path(run("git", "rev-parse", "--git-path", "info/exclude", cwd=self.repo))
        if not exclude.is_absolute():
            exclude = self.repo / exclude
        exclude.write_text("local-only/\n", encoding="utf-8")

        result = self.provision(branch="feature/local-settings")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        worktree = Path(json.loads(result.stdout)["path"])
        self.assertEqual("Test User", run("git", "config", "--local", "user.name", cwd=worktree))
        linked_exclude = Path(run("git", "rev-parse", "--git-path", "info/exclude", cwd=worktree))
        if not linked_exclude.is_absolute():
            linked_exclude = worktree / linked_exclude
        self.assertEqual(exclude.resolve(), linked_exclude.resolve())
        ignored = worktree / "local-only" / "settings.json"
        ignored.parent.mkdir()
        ignored.write_text("{}\n", encoding="utf-8")
        self.assertIn("local-only/", run("git", "check-ignore", "-v", str(ignored), cwd=worktree))
        self.assertEqual("", run("git", "status", "--porcelain", cwd=worktree))

    def test_ignored_project_codex_config_is_copied_to_new_worktree(self) -> None:
        source_config = self.repo / ".codex" / "config.toml"
        source_config.parent.mkdir()
        source_config.write_text(
            '[mcp_servers.xcode]\ncommand = "xcrun"\nargs = ["mcpbridge"]\n',
            encoding="utf-8",
        )

        result = self.provision(branch="feature/codex-config")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        worktree = Path(json.loads(result.stdout)["path"])
        self.assertEqual(source_config.read_bytes(), (worktree / ".codex" / "config.toml").read_bytes())
        self.assertEqual("", run("git", "status", "--porcelain", cwd=worktree))

    def test_tracked_project_codex_config_uses_git_checkout(self) -> None:
        source_config = self.repo / ".codex" / "config.toml"
        source_config.parent.mkdir()
        source_config.write_text('model = "gpt-5.6"\n', encoding="utf-8")
        run("git", "add", "-f", ".codex/config.toml", cwd=self.repo)
        run("git", "commit", "-m", "track project Codex config", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)
        self.base_commit = run("git", "rev-parse", "HEAD", cwd=self.repo)

        result = self.provision(branch="feature/tracked-codex-config")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        worktree = Path(json.loads(result.stdout)["path"])
        self.assertEqual(source_config.read_bytes(), (worktree / ".codex" / "config.toml").read_bytes())
        self.assertEqual("", run("git", "status", "--porcelain", cwd=worktree))

    def test_different_target_codex_config_is_not_overwritten(self) -> None:
        source_config = self.repo / ".codex" / "config.toml"
        source_config.parent.mkdir()
        source_config.write_text('model = "source"\n', encoding="utf-8")
        worktree = self.root / "project-feature-config-conflict"
        run(
            "git",
            "worktree",
            "add",
            "-b",
            "feature/config-conflict",
            str(worktree),
            self.base_commit,
            cwd=self.repo,
        )
        target_config = worktree / ".codex" / "config.toml"
        target_config.parent.mkdir()
        target_config.write_text('model = "target"\n', encoding="utf-8")

        result = self.provision(branch="feature/config-conflict")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("target local config differs from source", result.stderr)
        self.assertEqual('model = "target"\n', target_config.read_text(encoding="utf-8"))

    def test_unignored_local_codex_config_is_not_copied(self) -> None:
        (self.repo / ".gitignore").write_text(".ralph/\n", encoding="utf-8")
        run("git", "add", ".gitignore", cwd=self.repo)
        run("git", "commit", "-m", "do not ignore project Codex config", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)
        self.base_commit = run("git", "rev-parse", "HEAD", cwd=self.repo)
        source_config = self.repo / ".codex" / "config.toml"
        source_config.parent.mkdir()
        source_config.write_text('model = "local"\n', encoding="utf-8")

        result = self.provision(branch="feature/unignored-config")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("is not ignored in target worktree", result.stderr)
        worktree = self.root / "project-feature-unignored-config"
        self.assertFalse((worktree / ".codex" / "config.toml").exists())
        self.assertEqual("", run("git", "status", "--porcelain", cwd=worktree))

    @NEEDS_SYMLINKS
    def test_symlinked_codex_config_directory_is_rejected(self) -> None:
        outside = self.root / "outside-codex"
        outside.mkdir()
        (outside / "config.toml").write_text('model = "outside"\n', encoding="utf-8")
        (self.repo / ".codex").symlink_to(outside, target_is_directory=True)

        result = self.provision(branch="feature/symlinked-config")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("must be a regular file", result.stderr)

    def test_registered_branch_reuses_its_exact_worktree_path(self) -> None:
        custom_path = (self.root / "custom-location").resolve()
        run(
            "git",
            "worktree",
            "add",
            "-b",
            "feature/custom",
            str(custom_path),
            self.base_commit,
            cwd=self.repo,
        )

        result = self.provision(branch="feature/custom")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(str(custom_path), json.loads(result.stdout)["path"])

    def test_existing_unbound_branch_is_added_as_a_worktree(self) -> None:
        run("git", "branch", "feature/existing", self.base_commit, cwd=self.repo)

        result = self.provision(branch="feature/existing")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            str((self.root / "project-feature-existing").resolve()),
            json.loads(result.stdout)["path"],
        )

    def test_base_drift_stops_before_provisioning(self) -> None:
        (self.repo / "change.txt").write_text("remote advanced\n", encoding="utf-8")
        run("git", "add", "change.txt", cwd=self.repo)
        run("git", "commit", "-m", "advance base", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)

        result = self.provision(branch="feature/drifted")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("base drift", result.stderr)
        self.assertFalse((self.root / "project-feature-drifted").exists())

    def test_explicit_old_base_choice_allows_provisioning_from_the_recorded_commit(self) -> None:
        (self.repo / "change.txt").write_text("remote advanced\n", encoding="utf-8")
        run("git", "add", "change.txt", cwd=self.repo)
        run("git", "commit", "-m", "advance base", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)

        result = self.provision(branch="feature/old-base", allow_base_drift=True)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(self.base_commit, json.loads(result.stdout)["head"])

    def test_explicit_old_base_choice_reuses_a_synced_advanced_target(self) -> None:
        initial = self.provision(branch="feature/continued")
        self.assertEqual(0, initial.returncode, initial.stdout + initial.stderr)
        feature_path = Path(json.loads(initial.stdout)["path"])
        (feature_path / "feature.txt").write_text("completed ticket\n", encoding="utf-8")
        run("git", "add", "feature.txt", cwd=feature_path)
        run("git", "commit", "-m", "complete ticket", cwd=feature_path)
        run("git", "push", cwd=feature_path)
        feature_head = run("git", "rev-parse", "HEAD", cwd=feature_path)

        (self.repo / "base.txt").write_text("base advanced\n", encoding="utf-8")
        run("git", "add", "base.txt", cwd=self.repo)
        run("git", "commit", "-m", "advance base", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)

        result = self.provision(branch="feature/continued", allow_base_drift=True)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(feature_head, json.loads(result.stdout)["head"])

    def test_explicit_old_base_choice_reuses_synced_main_progress(self) -> None:
        (self.repo / "ticket.txt").write_text("completed ticket\n", encoding="utf-8")
        run("git", "add", "ticket.txt", cwd=self.repo)
        run("git", "commit", "-m", "complete ticket", cwd=self.repo)
        run("git", "push", "origin", "main", cwd=self.repo)
        advanced_head = run("git", "rev-parse", "HEAD", cwd=self.repo)

        result = self.provision(allow_base_drift=True)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(advanced_head, json.loads(result.stdout)["head"])

    def test_fetch_head_detects_drift_with_nonstandard_refspec(self) -> None:
        updater = self.root / "updater"
        run("git", "clone", str(self.remote), str(updater))
        run("git", "config", "user.name", "Test User", cwd=updater)
        run("git", "config", "user.email", "test@example.com", cwd=updater)
        (updater / "remote.txt").write_text("remote advanced\n", encoding="utf-8")
        run("git", "add", "remote.txt", cwd=updater)
        run("git", "commit", "-m", "advance remote", cwd=updater)
        run("git", "push", "origin", "main", cwd=updater)
        run("git", "config", "--unset-all", "remote.origin.fetch", cwd=self.repo)

        result = self.provision(branch="feature/refspec")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("base drift", result.stderr)
        self.assertFalse((self.root / "project-feature-refspec").exists())

    def test_occupied_deterministic_path_is_not_overwritten(self) -> None:
        occupied = self.root / "project-feature-occupied"
        occupied.mkdir()
        marker = occupied / "keep.txt"
        marker.write_text("keep\n", encoding="utf-8")

        result = self.provision(branch="feature/occupied")

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("target worktree path already exists", result.stderr)
        self.assertEqual("keep\n", marker.read_text(encoding="utf-8"))

    def test_dirty_target_worktree_is_rejected(self) -> None:
        (self.repo / "untracked.txt").write_text("dirty\n", encoding="utf-8")

        result = self.provision()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("is dirty", result.stderr)
        self.assertIn("?? untracked.txt", result.stderr)

    def test_unexpected_target_head_is_rejected(self) -> None:
        (self.repo / "local.txt").write_text("local commit\n", encoding="utf-8")
        run("git", "add", "local.txt", cwd=self.repo)
        run("git", "commit", "-m", "local advance", cwd=self.repo)

        result = self.provision()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("is not synchronized with `origin/main`", result.stderr)
        self.assertEqual("origin/main", run("git", "rev-parse", "--abbrev-ref", "main@{upstream}", cwd=self.repo))

    def test_unexpected_upstream_is_not_replaced(self) -> None:
        run("git", "remote", "add", "backup", str(self.remote), cwd=self.repo)
        run("git", "fetch", "backup", "main", cwd=self.repo)
        run("git", "branch", "--set-upstream-to=backup/main", "main", cwd=self.repo)

        result = self.provision()

        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        self.assertIn("tracks `backup/main`, expected `origin/main`", result.stderr)
        self.assertEqual("backup/main", run("git", "rev-parse", "--abbrev-ref", "main@{upstream}", cwd=self.repo))


class LockedRalphRunnerCliTests(GitRepoFixture):
    def wait_for(self, path: Path) -> None:
        deadline = time.monotonic() + 5
        while not path.exists():
            if time.monotonic() >= deadline:
                self.fail(f"timed out waiting for {path}")
            time.sleep(0.01)

    def wait_for_process_exit(self, pid: int) -> None:
        deadline = time.monotonic() + 5
        while True:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            if time.monotonic() >= deadline:
                self.fail(f"timed out waiting for process {pid} to exit")
            time.sleep(0.01)

    def start_holder(self, worktree: Path, marker: Path, release: Path) -> subprocess.Popen[str]:
        child = (
            "import os,pathlib,time; "
            f"pathlib.Path({str(marker)!r}).write_text(str(os.getpid())); "
            f"release=pathlib.Path({str(release)!r}); "
            "deadline=time.monotonic()+10; "
            "\nwhile not release.exists() and time.monotonic()<deadline: time.sleep(0.01)"
        )
        return subprocess.Popen(
            [
                sys.executable,
                str(LOCKED_RUNNER),
                "--worktree",
                str(worktree),
                "--",
                sys.executable,
                "-c",
                child,
            ],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def test_second_runner_for_same_worktree_is_rejected(self) -> None:
        marker = self.root / "holder-ready"
        release = self.root / "release-holder"
        holder = self.start_holder(self.repo, marker, release)
        self.addCleanup(lambda: holder.poll() is None and holder.kill())
        self.wait_for(marker)

        contender = subprocess.run(
            [
                sys.executable,
                str(LOCKED_RUNNER),
                "--worktree",
                str(self.repo),
                "--",
                sys.executable,
                "-c",
                "raise SystemExit(99)",
            ],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        self.assertEqual(2, contender.returncode, contender.stdout + contender.stderr)
        self.assertIn("LOCK BUSY", contender.stderr)
        release.write_text("release\n", encoding="utf-8")
        stdout, stderr = holder.communicate(timeout=5)
        self.assertEqual(0, holder.returncode, stdout + stderr)

    @unittest.skipIf(os.name == "nt", "Windows cannot hand the lock to the child; the wrapper holds it")
    def test_child_keeps_lock_after_wrapper_is_killed(self) -> None:
        marker = self.root / "orphan-ready"
        release = self.root / "release-orphan"
        holder = self.start_holder(self.repo, marker, release)
        self.wait_for(marker)
        child_pid = int(marker.read_text(encoding="utf-8"))

        def cleanup() -> None:
            release.write_text("release\n", encoding="utf-8")
            try:
                self.wait_for_process_exit(child_pid)
            except AssertionError:
                os.kill(child_pid, signal.SIGKILL)
            if holder.poll() is None:
                holder.kill()
                holder.wait(timeout=5)
            if holder.stdout is not None:
                holder.stdout.close()
            if holder.stderr is not None:
                holder.stderr.close()

        self.addCleanup(cleanup)
        holder.kill()
        holder.wait(timeout=5)

        contender = subprocess.run(
            [
                sys.executable,
                str(LOCKED_RUNNER),
                "--worktree",
                str(self.repo),
                "--",
                sys.executable,
                "-c",
                "raise SystemExit(99)",
            ],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        self.assertEqual(2, contender.returncode, contender.stdout + contender.stderr)
        self.assertIn("LOCK BUSY", contender.stderr)
        release.write_text("release\n", encoding="utf-8")
        self.wait_for_process_exit(child_pid)

    def test_different_worktrees_can_hold_locks_concurrently(self) -> None:
        other = (self.root / "other-worktree").resolve()
        run("git", "worktree", "add", "-b", "feature/other", str(other), self.base_commit, cwd=self.repo)
        release = self.root / "release-both"
        first_marker = self.root / "first-ready"
        second_marker = self.root / "second-ready"
        first = self.start_holder(self.repo, first_marker, release)
        second = self.start_holder(other, second_marker, release)
        self.addCleanup(lambda: first.poll() is None and first.kill())
        self.addCleanup(lambda: second.poll() is None and second.kill())

        self.wait_for(first_marker)
        self.wait_for(second_marker)
        self.assertIsNone(first.poll())
        self.assertIsNone(second.poll())

        release.write_text("release\n", encoding="utf-8")
        first_stdout, first_stderr = first.communicate(timeout=5)
        second_stdout, second_stderr = second.communicate(timeout=5)
        self.assertEqual(0, first.returncode, first_stdout + first_stderr)
        self.assertEqual(0, second.returncode, second_stdout + second_stderr)

    def test_child_runs_in_worktree_and_exit_code_is_forwarded(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(LOCKED_RUNNER),
                "--worktree",
                str(self.repo),
                "--",
                sys.executable,
                "-c",
                "import pathlib; print(pathlib.Path.cwd()); raise SystemExit(7)",
            ],
            text=True, encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        self.assertEqual(7, result.returncode, result.stdout + result.stderr)
        self.assertEqual(str(self.repo.resolve()), result.stdout.strip())


if __name__ == "__main__":
    unittest.main()

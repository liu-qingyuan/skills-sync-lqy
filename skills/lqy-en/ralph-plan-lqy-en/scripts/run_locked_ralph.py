#!/usr/bin/env python3
"""Run Ralph while holding the current worktree's OS file lock."""
from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from types import FrameType
from typing import IO

WINDOWS = os.name == "nt"
if WINDOWS:
    import msvcrt
else:
    import fcntl

# Windows locks byte ranges, not files: lock one byte far past the PID text so writes never touch it.
WINDOWS_LOCK_OFFSET = 1 << 30


def try_lock(lock_file: IO[str]) -> bool:
    """Take a non-blocking exclusive OS lock; the OS releases it when the holder exits."""
    try:
        if WINDOWS:
            lock_file.seek(WINDOWS_LOCK_OFFSET)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True


def windows_command_line(command: Sequence[str]) -> str | list[str]:
    """Resolve npm `.cmd` shims, which CreateProcess only starts through cmd.exe."""
    program = shutil.which(command[0]) or command[0]
    if not program.lower().endswith((".cmd", ".bat")):
        return [program, *command[1:]]
    if any(c in arg for arg in command for c in '"%\r\n'):
        raise OSError(f"cannot pass quotes, `%` or newlines through `{program}` safely")
    # Quote every argument so cmd.exe keeps <, >, & and | literal.
    return " ".join(f'"{arg}"' for arg in (program, *command[1:]))


def git_worktree_root(path: Path) -> Path:
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
        raise OSError(f"cannot resolve Git worktree: {detail}")
    return Path(result.stdout.strip()).resolve()


def run_locked(worktree: Path, command: Sequence[str]) -> int:
    root = git_worktree_root(worktree)
    state_dir = root / ".ralph"
    state_dir.mkdir(exist_ok=True)
    lock_path = state_dir / "worker.lock"

    with lock_path.open("a+", encoding="utf-8") as lock_file:
        if not try_lock(lock_file):
            print(f"LOCK BUSY: another Ralph worker holds `{lock_path}`", file=sys.stderr)
            return 2

        lock_file.seek(0)
        lock_file.truncate()
        lock_file.write(f"pid={os.getpid()}\n")
        lock_file.flush()

        if WINDOWS:
            # Windows cannot hand the lock to the child, so the lock lives exactly as long as this wrapper.
            child = subprocess.Popen(windows_command_line(command), cwd=root)
        else:
            child = subprocess.Popen(
                command,
                cwd=root,
                start_new_session=True,
                pass_fds=(lock_file.fileno(),),
            )
        previous_handlers: dict[int, signal.Handlers] = {}

        def forward(signum: int, _frame: FrameType | None) -> None:
            if child.poll() is not None:
                return
            if not WINDOWS:
                os.killpg(child.pid, signum)
            elif signum != signal.SIGINT:
                # Ctrl+C already reaches the child through the shared console.
                child.terminate()

        for signum in (signal.SIGINT, signal.SIGTERM):
            previous_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, forward)
        try:
            return child.wait()
        finally:
            for signum, handler in previous_handlers.items():
                signal.signal(signum, handler)


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a command while holding `.ralph/worker.lock`.")
    parser.add_argument("--worktree", default=".", help="Target Git worktree path.")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Command to run after `--`.")
    args = parser.parse_args(argv)
    if args.command[:1] == ["--"]:
        args.command = args.command[1:]
    if not args.command:
        parser.error("a command is required after `--`")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run_locked(Path(args.worktree), args.command)
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Pipes otherwise use the Windows ANSI code page.
    raise SystemExit(main())

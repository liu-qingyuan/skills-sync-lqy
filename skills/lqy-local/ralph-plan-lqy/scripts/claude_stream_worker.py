#!/usr/bin/env python3
"""Run Claude Code for Open Ralph with streaming kept on.

Open Ralph decides completion from the last non-empty line of the worker's raw
stdout. With `--output-format stream-json` that line is always the final
`{"type":"result",...}` record, so a completion promise is never seen. This
relays the stream unchanged and then repeats the last line of the final answer
as plain text, which is what Ralph compares.

Use through `RALPH_CLAUDE_BINARY=<this file>`. The real CLI is `claude`, or the
path in `RALPH_PLAN_CLAUDE`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def final_line(record_line: bytes) -> str | None:
    """Last non-empty line of the answer in a stream-json `result` record."""
    if not record_line.lstrip().startswith(b"{"):
        return None
    try:
        record = json.loads(record_line)
    except ValueError:
        return None
    if not isinstance(record, dict) or record.get("type") != "result":
        return None
    answer = record.get("result")
    if not isinstance(answer, str):
        return None
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    return lines[-1] if lines else None


def main() -> int:
    command = [os.environ.get("RALPH_PLAN_CLAUDE", "claude"), *sys.argv[1:]]
    out = sys.stdout.buffer
    last = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as worker:
        assert worker.stdout is not None
        for line in worker.stdout:
            out.write(line)
            out.flush()
            last = final_line(line) or last
        code = worker.wait()
    if last is not None:
        out.write(b"\n" + last.encode() + b"\n")
        out.flush()
    return code


if __name__ == "__main__":
    sys.exit(main())

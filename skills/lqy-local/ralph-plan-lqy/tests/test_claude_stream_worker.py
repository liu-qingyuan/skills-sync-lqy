from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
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


SKILL_ROOT = Path(__file__).resolve().parents[1]
WORKER = SKILL_ROOT / "scripts" / "claude_stream_worker.py"
CLAUDE_RUNTIME = SKILL_ROOT.parents[1] / "matt-lqy-core" / "setup-matt-pocock-skills-lqy" / "agent-runtime-claude-code.md"
TOKEN = "<promise><ralph-finished-no-ready-issues/></promise>"


def last_non_empty_line(output: str) -> str:
    """Mirror Open Ralph's completion check: the last non-empty stripped line."""
    return [line.strip() for line in output.splitlines() if line.strip()][-1]


class ClaudeStreamWorkerTests(unittest.TestCase):
    def run_worker(self, records: list[str], exit_code: int = 0) -> tuple[subprocess.CompletedProcess[str], Path]:
        tmp = Path(tempfile.mkdtemp())
        stream = tmp / "stream.jsonl"
        stream.write_text("".join(record + "\n" for record in records), encoding="utf-8")
        args_file = tmp / "args.json"
        fake = tmp / "claude"
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            f"open({str(args_file)!r}, 'w').write(json.dumps(sys.argv[1:]))\n"
            f"sys.stdout.write(open({str(stream)!r}).read())\n"
            f"sys.exit({exit_code})\n",
            encoding="utf-8",
        )
        make_executable(fake)
        env = {**os.environ, "RALPH_PLAN_CLAUDE": str(fake)}
        result = subprocess.run(
            [sys.executable, str(WORKER), "-p", "prompt", "--output-format", "stream-json"],
            capture_output=True, text=True, encoding="utf-8", env=env, check=False,
        )
        return result, args_file

    def test_relays_stream_and_ends_with_the_final_answer_line(self) -> None:
        records = [
            json.dumps({"type": "assistant", "message": "working"}),
            json.dumps({"type": "result", "result": f"No ready issues.\n\n{TOKEN}\n"}),
        ]
        result, args_file = self.run_worker(records)

        self.assertEqual(0, result.returncode)
        self.assertTrue(result.stdout.startswith("".join(r + "\n" for r in records)))
        self.assertEqual(TOKEN, last_non_empty_line(result.stdout))
        self.assertEqual(["-p", "prompt", "--output-format", "stream-json"], json.loads(args_file.read_text(encoding="utf-8")))

    def test_without_result_record_output_is_unchanged_and_exit_code_kept(self) -> None:
        records = [json.dumps({"type": "assistant", "message": "partial"}), "not json"]
        result, _ = self.run_worker(records, exit_code=3)

        self.assertEqual(3, result.returncode)
        self.assertEqual("".join(r + "\n" for r in records), result.stdout)

    def test_claude_code_runtime_points_ralph_at_the_worker(self) -> None:
        argv = shlex.split(CLAUDE_RUNTIME.read_text(encoding="utf-8").replace("\\\n", " "))
        binaries = [arg.split("=", 1)[1] for arg in argv if arg.startswith("RALPH_CLAUDE_BINARY=")]
        self.assertEqual(["<skills-root>/ralph-plan-lqy/scripts/claude_stream_worker.py"], binaries)
        self.assertTrue(os.access(WORKER, os.X_OK))


if __name__ == "__main__":
    unittest.main()

"""Persistent subprocess sessions for terminal-style project interaction."""

import os
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

try:
    from .config import MAX_OUTPUT_CHARACTERS, RUN_TIMEOUT_SECONDS
    from .models import Project
    from .console_runner import PROMPT
except ImportError:
    from config import MAX_OUTPUT_CHARACTERS, RUN_TIMEOUT_SECONDS
    from models import Project
    from console_runner import PROMPT


def python_executable() -> str:
    """Find the interpreter for child projects, including PythonAnywhere WSGI."""
    configured = os.environ.get("PROJECT_PYTHON_EXECUTABLE")
    candidates = [
        configured,
        str(Path(sys.prefix) / "bin" / "python"),
        str(Path(sys.prefix) / "Scripts" / "python.exe"),
        sys.executable,
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return sys.executable


class ProjectSession:
    def __init__(self, project: Project):
        self.project = project
        self.process = subprocess.Popen(
            [python_executable(), str(Path(__file__).with_name("console_runner.py")), str(project.entrypoint)],
            cwd=project.path,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"},
        )
        self.output_queue: queue.Queue[str | None] = queue.Queue()
        self.output = ""
        threading.Thread(target=self._read_output, daemon=True).start()

    def _read_output(self):
        assert self.process.stdout is not None
        for line in self.process.stdout:
            self.output_queue.put(line)
        self.output_queue.put(None)

    def advance(self, answer: str = "") -> tuple[str, bool]:
        if answer and ("\n" in answer or "\r" in answer or len(answer) > 500):
            return self.output + "\nEnter one line of up to 500 characters.", True
        if answer and self.project.name == "Day 5" and not (
            answer.isdecimal() and int(answer) <= 100
        ):
            return self.output + "\nChoose a count from 0 to 100.", True
        if answer:
            if self.process.stdin is None:
                return "The project input stream is unavailable.", False
            self.process.stdin.write(answer + "\n")
            self.process.stdin.flush()
            self.output += answer + "\n"
        deadline = time.monotonic() + RUN_TIMEOUT_SECONDS
        ended = False
        while time.monotonic() < deadline:
            try:
                line = self.output_queue.get(timeout=0.1)
            except queue.Empty:
                # Only the reader's EOF sentinel guarantees all output was drained.
                continue
            if line is None:
                ended = True
                break
            if line.endswith(PROMPT + "\n"):
                self.output += line.removesuffix(PROMPT + "\n")
                break
            self.output += line
        if self.process.poll() is not None:
            ended = True
        if time.monotonic() >= deadline and not ended:
            self.output += f"\n\nThe project exceeded the {RUN_TIMEOUT_SECONDS}-second limit."
            ended = True
        if ended:
            self.close()
        if self.project.name == "Day 7":
            # The exercise prints its solution immediately before the first puzzle.
            self.output = re.sub(r"(?m)^[a-z]+\n(?=Word to guess: _+\n)", "", self.output, count=1)
        if self.project.name == "Day 9":
            self.output = self.output.rsplit("\n" * 20, 1)[-1]
        display_output = self.output
        if len(display_output) > MAX_OUTPUT_CHARACTERS:
            self.output = display_output = "[Earlier output truncated]\n" + self.output[-MAX_OUTPUT_CHARACTERS:]
        return display_output, not ended

    def close(self):
        if self.process.stdin:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        if self.process.stdout:
            self.process.stdout.close()

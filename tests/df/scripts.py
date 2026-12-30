"""A temporary project, and the two scripts as a skill runs them."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "plugins" / "df" / "scripts"


class ScriptTestCase(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(temp.name).resolve()
        self.home, self.root = self.top / "home", self.top / "shop"
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.env |= {"DUCK_FLAMINGO_HOME": str(self.home)}
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Anna")
        self.git("config", "user.email", "anna@example.com")
        self.write({"todo.py": "print('milk')\n"})
        self.commit("feat: todo list")

    def git(self, *args: str) -> str:
        done = subprocess.run(["git", *args], cwd=self.root, env=self.env, check=True, capture_output=True)
        return done.stdout.decode().strip()

    def write(self, files: dict[str, str], top: Path | None = None) -> None:
        for name, text in files.items():
            path = (top or self.root) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode())

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def run_script(self, script: str, args: tuple[str, ...], text: str, cwd: Path | None) -> tuple[int, str, str]:
        command = [sys.executable, str(SCRIPTS / script), *args]
        done = subprocess.run(
            command, check=False, cwd=cwd or self.root, env=self.env, input=text.encode(), capture_output=True
        )
        return done.returncode, done.stdout.decode(), done.stderr.decode()

    def ok(self, script: str, *args: str, text: str = "", cwd: Path | None = None) -> str:
        code, out, err = self.run_script(script, args, text, cwd)
        self.assertEqual((code, err), (0, ""), out)
        return out

    def refused(self, script: str, *args: str, text: str = "", cwd: Path | None = None) -> str:
        """The error of a command that fails with one sentence and changes no file."""
        before = self.snapshot()
        code, out, err = self.run_script(script, args, text, cwd)
        self.assertEqual((code, out), (1, ""), err)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertEqual(self.snapshot(), before)
        return err

    def snapshot(self) -> dict[str, bytes]:
        return {str(p): p.read_bytes() for p in self.top.rglob("*") if p.is_file() and ".git" not in p.parts}

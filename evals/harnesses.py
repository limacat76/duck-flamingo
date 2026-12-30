"""How each harness runs one isolated session, and how to read what the session did."""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Plugin:
    """A row of config.py: where the skills of one plugin are."""

    name: str
    root: str
    files: tuple[str, ...]
    cases: str


@dataclass(frozen=True)
class Model:
    name: str
    effort: str


@dataclass(frozen=True)
class Limits:
    """What stops one session. Claude Code reads the amount, and Grok Build reads the turns."""

    usd: float
    turns: int
    seconds: int = 900


@dataclass(frozen=True)
class Answer:
    reply: str
    tools: list[tuple[str, dict]]
    session_cost: float | None
    model_id: str
    error: str | None = None
    stops_everything: bool = False


TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,EnterWorktree,ExitWorktree,WebSearch,WebFetch"
# Grok Build has no option for "no tools", so a session without them loses the ones that read files.
GROK_WITHOUT_FILE_TOOLS = ["--disallowed-tools", "read_file,run_terminal_command,grep,list_dir"]
GROK_WITHOUT_FILE_TOOLS += ["--deny", "Read(*)", "--deny", "Bash(*)"]
KEPT_VARIABLES = {"CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR"}
KEPT_VARIABLES |= {"CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"}
HARNESS_VARIABLES = ("CLAUDE", "GROK_", "ANTHROPIC_MODEL", "GIT_", "XDG_")
LIMIT_REPLY = re.compile(r"\s*(You['’]ve hit your .{0,40}limit|API Error)")


def _environment(variables: dict[str, str]) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(HARNESS_VARIABLES) or k in KEPT_VARIABLES}
    return env | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull} | variables


def _run(command: list[str], cwd: Path, env: dict[str, str], seconds: int) -> tuple[list[dict], str, bool]:
    """The events of a command that prints one JSON object per line, its error output, and whether it timed out."""
    timed_out = False
    with subprocess.Popen(
        command, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ) as process:
        try:
            output, errors = process.communicate(timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            process.terminate()  # Grok Build stops its background service only when it can end by itself
            try:
                output, errors = process.communicate(timeout=20)
            except subprocess.TimeoutExpired:
                process.kill()
                output, errors = process.communicate()
    events = []
    for line in output.decode(errors="replace").splitlines():
        if line.startswith("{"):
            with contextlib.suppress(json.JSONDecodeError):  # a line cut by the timeout
                events.append(json.loads(line))
    return events, errors.decode(errors="replace").strip()[-300:], timed_out


class ClaudeCode:
    def __init__(
        self, model: Model, limits: Limits, cwd: Path, plugin: Path | None, tools: bool, variables: dict[str, str]
    ) -> None:
        self.model, self.limits, self.cwd, self.plugin, self.tools = model, limits, cwd, plugin, tools
        self.env = _environment(variables)
        self.home = Path.home()
        self.session_id = str(uuid.uuid4())
        self.started = False

    def send(self, message: str) -> Answer:
        command = ["claude", "-p", message, "--model", self.model.name, "--effort", self.model.effort]
        command += ["--setting-sources", "project", "--strict-mcp-config"]
        command += ["--output-format", "stream-json", "--verbose", "--max-budget-usd", str(self.limits.usd)]
        command += ["--plugin-dir", str(self.plugin)] if self.plugin else []
        command += ["--permission-mode", "acceptEdits", "--allowedTools", TOOLS] if self.tools else ["--tools", ""]
        command += ["--resume" if self.started else "--session-id", self.session_id]
        self.started = True
        events, errors, timed_out = _run(command, self.cwd, self.env, self.limits.seconds)
        tools = [
            (block["name"], block["input"])
            for event in events
            if event.get("type") == "assistant"
            for block in event["message"]["content"]
            if block["type"] == "tool_use"
        ]
        model_id = next((event["model"] for event in events if event.get("subtype") == "init"), "")
        if timed_out:
            return Answer("", tools, None, model_id, f"timeout after {self.limits.seconds} s")
        result = next((event for event in reversed(events) if event.get("type") == "result"), None)
        if result is None:
            return Answer("", tools, None, model_id, f"claude gave no result: {errors}", stops_everything=True)
        reply = result.get("result") or ""
        cost = result.get("total_cost_usd")  # includes the earlier messages of the session
        if result.get("subtype") == "error_max_budget_usd":
            return Answer(reply, tools, cost, model_id, f"the session reached its limit of ${self.limits.usd:.2f}")
        if result.get("is_error") or LIMIT_REPLY.match(reply):
            reason = f"claude reported: {reply.strip()[:200] or result.get('subtype')}"
            return Answer(reply, tools, cost, model_id, reason, stops_everything=True)
        return Answer(reply, tools, cost, model_id)


class GrokBuild:
    def __init__(
        self,
        model: Model,
        limits: Limits,
        cwd: Path,
        plugin: Path | None,
        tools: bool,
        variables: dict[str, str],
        home: Path,
        root: Path,
    ) -> None:
        self.model, self.limits, self.cwd, self.tools, self.home = model, limits, cwd, tools, home
        self.session_id = str(uuid.uuid4())
        self.started = False
        self.cost: float | None = 0.0
        settings = home / ".grok"
        settings.mkdir()
        user_settings = Path(os.environ.get("GROK_HOME") or Path.home() / ".grok")
        login = os.environ.get("GROK_AUTH_PATH") or user_settings / "auth.json"
        self.env = _environment(variables) | {
            "HOME": str(home),
            "GROK_HOME": str(settings),
            # The session renews the login in the file of the user. A copy could make that file invalid.
            "GROK_AUTH_PATH": str(login),
            "GROK_MEMORY": "0",
            "GROK_DISABLE_AUTOUPDATER": "1",
        }
        if plugin:
            shutil.copytree(plugin, settings / "plugins" / plugin.name)
            (settings / "config.toml").write_text(f"[plugins]\nenabled = [{json.dumps(plugin.name)}]\n")
        (settings / "trusted_folders.toml").write_text(
            "".join(
                f"[folders.{json.dumps(str(folder))}]\ntrusted = true\ndecided_at = 1\n"
                for folder in dict.fromkeys((root, cwd))
            )
        )

    def send(self, message: str) -> Answer:
        command = ["grok", "-p", message, "--model", self.model.name, "--effort", self.model.effort]
        command += ["--output-format", "streaming-json", "--max-turns", str(self.limits.turns)]
        command += ["--always-approve"] if self.tools else GROK_WITHOUT_FILE_TOOLS
        command += ["--resume" if self.started else "--session-id", self.session_id]
        self.started = True
        events, errors, timed_out = _run(command, self.cwd, self.env, self.limits.seconds)
        calls = [number for number, event in enumerate(events) if event["type"] == "tool_call"]
        tools = [(events[number]["toolName"], events[number].get("rawInput") or {}) for number in calls]
        # The text before the last tool call says what the agent is doing. The reply comes after it.
        last = events[calls[-1] + 1 :] if calls else events
        reply = "".join(event["data"] for event in last if event["type"] == "text")
        end = next((event for event in reversed(events) if event["type"] in ("end", "error")), None)
        cost = (end or {}).get("total_cost_usd")  # of this message only
        self.cost = None if cost is None or self.cost is None else self.cost + cost
        model_id = next(iter((end or {}).get("modelUsage") or {}), "")
        if timed_out:
            return Answer(reply, tools, self.cost, model_id, f"timeout after {self.limits.seconds} s")
        if end is None:
            return Answer(reply, tools, self.cost, model_id, f"grok gave no result: {errors}", stops_everything=True)
        if end["type"] == "error":
            reason = f"grok reported: {str(end.get('message'))[:200]}"
            return Answer(reply, tools, self.cost, model_id, reason, stops_everything=True)
        if end["stopReason"] != "end_turn":
            return Answer(reply, tools, self.cost, model_id, f"the session stopped: {end['stopReason']}")
        return Answer(reply, tools, self.cost, model_id)


HARNESSES = ("claude-code", "grok-build")


@contextlib.contextmanager
def open_session(
    harness: str,
    model: Model,
    limits: Limits,
    cwd: Path,
    *,
    root: Path | None = None,
    plugin: Path | None = None,
    tools: bool = True,
    variables: dict[str, str] | None = None,
) -> Iterator[ClaudeCode | GrokBuild]:
    """A session without user settings, other plugins, or MCP servers. `root` is the repository that contains `cwd`."""
    if harness == "claude-code":
        yield ClaudeCode(model, limits, cwd, plugin, tools, variables or {})
        return
    home = Path(tempfile.mkdtemp(prefix="home-")).resolve()
    try:
        yield GrokBuild(model, limits, cwd, plugin, tools, variables or {}, home, root or cwd)
    finally:
        shutil.rmtree(home, ignore_errors=True)

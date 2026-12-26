from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Harness:
    model: str
    effort: str
    starts_sessions: bool


HARNESSES: dict[str, Harness] = {
    "claude-code": Harness("sonnet", "medium", True),
    "grok-build": Harness("grok-4.7[fast=false,context=256k]", "medium", False),
}

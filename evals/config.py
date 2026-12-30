"""What is specific to this repository. The other files of the runner are the same in every repository."""

from harnesses import Limits, Model, Plugin

PLUGINS = (
    Plugin("df", root="plugins/df", files=(".claude-plugin", "skills", "scripts"), cases="evals/df"),
    Plugin("ddt", root="plugins/ddt", files=(".claude-plugin", "skills"), cases="evals/ddt"),
)
MODELS = {
    "claude-code": Model("sonnet", "medium"),
    "grok-build": Model("grok-4.7[fast=false,context=256k]", "medium"),
}
MAIN_BRANCH = "main"
LIMITS = Limits(usd=2.0, turns=60)
BUDGET = 5.0
RUN_COST = 0.15
HOME_DIRECTORIES = (".duck-flamingo",)
HOME_VARIABLE = "DUCK_FLAMINGO_HOME"
PROJECT_NAME = "todo"
UNWATCHED_FILES = ("tasks.json",)

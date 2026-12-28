"""What is specific to this repository. The other files of the runner are the same in every repository."""

from harnesses import Limits, Model, Plugin

PLUGINS = (
    Plugin("df", root="plugins/df", files=(".claude-plugin", "skills"), cases="evals/df"),
    Plugin("ddt", root="plugins/ddt", files=(".claude-plugin", "skills"), cases="evals/ddt"),
)
MODELS = {
    "claude-code": Model("sonnet", "medium"),
    "grok-build": Model("grok-4.7[fast=false,context=256k]", "medium"),
}
MAIN_BRANCH = "main"  # a skill changed when it differs from the point where the branch left this one
LIMITS = Limits(usd=2.0, turns=60)  # one session
BUDGET = 5.0  # one branch, in USD
RUN_COST = 0.15  # used when there is no saved run on the same model
HOME_DIRECTORIES = (".duck-flamingo",)  # in the home of the user: sessions must leave them unchanged
PROJECT_NAME = "todo"  # the directory of the starting project
UNWATCHED_FILES = ("tasks.json",)  # what the starting project writes when it runs

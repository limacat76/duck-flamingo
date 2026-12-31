> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: a pull request that changes the skills of a plugin, or the scripts that they run, gives that plugin a new version.
Reason: whoever already installed the plugin does not receive a change that keeps the same version.
Check: list the changed files with `git diff --name-only <base>...HEAD -- plugins`. For each plugin with a changed file in `plugins/<plugin>/skills/` or `plugins/<plugin>/scripts/`, compare `version` in `plugins/<plugin>/.claude-plugin/plugin.json` with the one in the base. The version in the pull request is higher. One new version for the whole pull request is enough.

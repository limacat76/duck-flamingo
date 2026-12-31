> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: a pull request that changes the skills or the evals of a plugin gives that plugin a new version. The skills of a plugin include the scripts that they run.

Ok, le eval delle plugin valgono? Forse bastano le skill e gli script su cui girano, le eval invece no.

Check: list the changed files with `git diff --name-only <base>...HEAD -- plugins evals`. For each plugin with a changed file in `plugins/<plugin>/skills/`, `plugins/<plugin>/scripts/`, or `evals/<plugin>/`, compare `version` in `plugins/<plugin>/.claude-plugin/plugin.json` with the one in the base. It is higher. One new version for the whole pull request is enough.

Non dovrebbe essere "If should be higher?" (Chiedo, dimmi se "It is higher." va bene così).
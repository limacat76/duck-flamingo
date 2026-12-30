> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: `df-docs/` is deleted before the pull request.
Reason: its documents describe what the user wanted before the code existed, and they mislead whoever reads them later.
Check: list the files of the branch under `df-docs/`, such as with `git ls-files df-docs`. The list is empty.

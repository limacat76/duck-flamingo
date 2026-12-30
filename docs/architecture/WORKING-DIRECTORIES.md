# Working directories

A skill that needs files of its own while it works puts them in one directory of the checkout. Git does not show them, and the `.gitignore` of the project does not change.

Who reads the files decides where the directory goes:

| The files | Directory | Example |
|---|---|---|
| The user can review them | `<plugin>-<work>/`, at the root of the checkout | `df-braindump/` |
| They are an implementation detail | `<skill>/`, in the hidden directory of the plugin | `.duck-flamingo/df-grade/` |

- The skill creates the directory with a `.gitignore` that contains only the line `*`. Git then ignores the whole directory, that file included. In `.duck-flamingo/`, the shared rules next to it stay under git.
- The directory is in the current checkout, so each worktree has its own.
- The files are temporary. What has to survive goes into the repository, under git.

| Directory | Who writes it | Content |
|---|---|---|
| `df-braindump/` | `/df:df-braindump` | The words of the user and the open questions |
| `df-expand/` | `/df:df-expand` | The concept and the open suggestions |
| `.duck-flamingo/df-grade/` | `/df:df-grade` | The last result of the review, and the diff for the reviewers |
| `ddt-skills-audit/` | `/ddt:skills-audit` | The conditions, the sessions, and the diffs of the ablation |
| `ddt-evals/` | The runner of the evals, here and in the repositories that use `/ddt:implement-skills-eval` | The frozen skills, the runs, and what the branch has spent |

A directory such as `build/` is not a good place, because a clean build can delete it. For the evals, that also deletes the record of what the branch has spent.

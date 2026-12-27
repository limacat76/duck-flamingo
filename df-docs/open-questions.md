# Open questions

## Where does the runner of the evals save its runs?

The runner saves them in `build/eval/`, and `/ddt:implement-skills-eval` adds `build/` to the `.gitignore` of the [other repository](implement-skills-eval.md#3-implement). In a project that already uses `build/`, a clean build can delete the runs, and with them the record of what the branch has spent.

**Requirement.** The runner saves its runs in `ddt-evals/`, with the [pattern of the working directories](documentation.md), here and in the template. The `.gitignore` of the other repository then stays as it is.

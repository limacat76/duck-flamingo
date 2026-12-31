> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why not
Rule: when the project has no open Duck Flamingo design, `/df:df-handoff` writes the handoff file and makes no commit. A design that is already implemented does not count as open.
Reason: a handoff can be only a note about a problem that an agent found, and a commit for each one would spam the project of the user for nothing.
Check: in `plugins/df/skills/df-handoff/SKILL.md`, look for a step that commits, and at whether it applies only with an open design. In `evals/df/df-handoff.py`, the cases without an open design expect no new commit.

# Documentation

## `docs/EVALS.md`

**Requirement.** `docs/EVALS.md` documents these points:

- each skill starts with three cases, from saved runs of Duck Flamingo
- three cases should be enough, and the design of a more complex skill can propose another one
- a new skill or a change of behavior adds or changes cases first, as in TDD
- each harness runs its own evals, on the model and the effort in the [table of the harnesses](runner.md#harnesses)
- on Claude Code the evals run only on Sonnet

**Why.** Opus is expected to perform better, at a higher cost.

**Requirement.** `docs/EVALS.md` also holds the commands of the [runner](runner.md), how to add a case, and all the rules in [Rounds](rounds.md). It has these sections: when to run the evals, the steps, when a round passes, budget and when to ask, how to write a case.

## Three rules from the pstack `Eval` playbook

**Requirement.** `docs/EVALS.md` adopts these three rules, in the form that [Rounds](rounds.md) gives them:

| Rule | Why it is good here |
|---|---|
| Fix the threshold before running | Without it, every failure asks for another edit, and a full pass of many sessions is out of reach even for a good skill |
| Skip full evals for mechanical fixes | It limits the cost to edits that can change behavior |
| Call small gaps inconclusive | With three runs for each case, one run of difference is usually chance |

**Requirement.** The rules are in `docs/EVALS.md`, and `AGENTS.md` only points to it.

**Why.** Every agent session loads `AGENTS.md`, and only the sessions that change a skill need the rules. The pointer is needed, because an agent does not look for the file on its own.

## `AGENTS.md`

**Requirement.** The section "After you change a skill" becomes:

```markdown
# After you change a skill

1. Run `python3 -m unittest discover -s tests`. It checks that the text repeated in two skills is the same, and that the eval checks work.
2. If the behavior of the skill changes, read [docs/EVALS.md](docs/EVALS.md) before you edit the skill or start a session. It says which evals to run, how much they can cost, and when to stop and ask the user. These rules apply even when a design or a mode tells you not to ask.
```

**Requirement.** The section "When you refine the design in df-mode" gets this paragraph:

```markdown
When a design changes the behavior of a skill, add this sentence to the implementer section of `df-docs/README.md`: "Eval sessions are the exception: follow `docs/EVALS.md`, which says when to stop and ask."
```

**Why.** The implementer reads `df-docs/README.md` first, and the standard text there says not to stop and ask.

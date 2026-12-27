# Open questions

## Does the ablation also judge the skills that a repository ships?

In a repository such as this one, the skills in `plugins/` are the product. An agent that works on the repository does not use them, so the ablation finds them unopened and useless, and the [audit](skills-audit.md) deletes them.

**Proposal.** The ablation judges only the text that agents read when they work on the repository. For the skills that the repository ships, the audit does only steps 1 and 2: it deletes the claims that repeat something, and turns the enforceable ones into checks. The evals of `/ddt:implement-skills-eval` say if a shipped skill still works after that.

Ok.

## Can the prune rule delete a rule about security, data loss, or money?

One or two tasks rarely meet the rare case that such a rule prevents, for example "ask before you go over the budget". The [prune rule](ablation.md#the-prune-rule) then deletes the rule, because it shows no effect on the score.

**Proposal.** These rules stay out of the prune rule. The audit turns them into checks where it can, shortens the others, and lists them in the report, so that the user decides.

Ok.
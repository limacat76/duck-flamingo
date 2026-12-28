# Open questions

## 1. Does the ablation protect the rules about security, data loss, or money?

The two choices are:

- **Protected:** these rules stay, whatever the scores. They are in all three conditions.
- **Not protected:** these rules are in A and follow the [prune rule](ablation.md#the-prune-rule) like the other text. The review of the pull request finds the ones that have to come back.

A capable reviewer finds the deleted rules in the diff and asks for them back. Without the protection, the result is then the same after one more round of review, but only if somebody reviews the pull request with care.

**Proposal.** Protected. The choice also decides the texts about these rules in [step 2](skills-audit.md#2-enforce-and-prune), [step 3](skills-audit.md#3-ablation), and [step 4](skills-audit.md#4-report) of the audit, and in the [minimal root instructions](ablation.md#the-minimal-root-instructions).

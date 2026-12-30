---
name: df-grade
description: Reviews a branch or a pull request against the rules of the project and its Duck Flamingo design, with a reviewer in a new context and a proof for each judgment. Use when the user runs /df:df-grade, when the implementation of a design is finished, or when the user asks to check a pull request against the rules.
---

# /df:df-grade

Read [rule.md](../df-rules/rule.md) first. It says what a rule is, where the rules are, and how to call `rules.py`. `grade.py` is next to it, and you call it in the same way.

You prepare the review and report it. Reviewers with a new context give the judgments, because who wrote the code tends to confirm their own choices.

## What to review

| Command | What it reviews |
|---|---|
| `/df:df-grade` | The current branch, before its pull request |
| `/df:df-grade 42` | The pull request 42 of someone else. The current checkout does not change |

The user can also name the target branch or the model, such as `/df:df-grade with opus`.

## Steps

1. **Settings.** Run `rules.py setup`:

   | It says | What you do |
   |---|---|
   | `rules: off` | Propose `/df:df-rules-setup`, and stop |
   | `review on this machine: off` | Say so, and that `/df:df-rules-setup` turns it on again. Stop |
   | `review on this machine: ask` | Follow [The first review on this machine](#the-first-review-on-this-machine) |
   | `review on this machine: on` | Continue. If there is no `Model-<harness>` line for your harness, ask only which model to use |

   Then find the design directory, as [rule.md](../df-rules/rule.md#the-script) says.

   A model that the user names in the command is for this review only. If the settings have no model for your harness, save it there with `Review: on`, and start without a question.

2. **Branches.** Find the target branch, which receives the pull request: the one that the user names, or the one of the pull request, with `gh pr view --json baseRefName`. If neither works, leave `--target` out, and the script uses the main branch.

   On your own branch, commit your changes first: the reviewers read the diff of the commits. If the uncommitted changes are not yours, leave them, and name them in the result.

   For the pull request of someone else, also get its last commit. Do not switch the branch:

   ```bash
   git fetch origin <target branch>
   git fetch origin pull/42/head
   git rev-parse FETCH_HEAD
   ```

3. **Rules.** Run `rules.py list --text`. For the pull request of someone else, add `--at <commit>`. Then decide which rules are active:

   - A rule with `Active: no`, in any language, is not active. For the same file name, the personal level wins.
   - Look for rules that contradict each other, also between the two levels. Both stay active, and the result names them.
   - On your own branch, the rule that says that the design directory is deleted before the pull request waits while that directory exists. Pass it with `--last-step`, not with `--active`.

4. **Materials.** Run `prepare` with the file names of the active rules, and of the shared rules that only the personal level suspends:

   ```bash
   python3 <plugin>/scripts/grade.py prepare --active SHOP-1-csv-columns.md SHOP-3-colors.md --suspended SHOP-2-cache.md
   ```

   | Option | When you add it |
   |---|---|
   | `--target <branch>` | You know the target branch |
   | `--head <commit> --name pr-42` | The pull request is of someone else |
   | `--suspended <rules>` | The personal level suspends these shared rules |
   | `--suspended-for-everyone <rules>` | These shared rules have `Active: no` in the shared level |
   | `--suspended-before <rules>` | The branch changed or deleted these shared rules, and their earlier text already had `Active: no`. Nobody judges them |

   If the script says that the branch changed or deleted a shared rule, read its earlier text in `reviewer-<n>.md`. If that text was suspended, run `prepare` again with `--suspended-before`. If the script names shared rules that are only in the target branch, read them, and look for a contradiction with the rules of the branch.

5. **Start.** Say in one line how many rules you review, with how many reviewers, on which model, and against which target branch. Do not wait for an answer.

6. **Reviewers.** Start one subagent for each `reviewer-<n>.md` that `prepare` printed, with the model of the settings, and with only this prompt:

   ```text
   Read <this skill>/reviewer.md and <path of reviewer-1.md>, and follow them.
   ```

   Do not add a summary of the work or an opinion. If your harness refuses the model, use the one of the session, and say it in the result. Wait for all the reviewers. If a judgment is missing or has no proof, ask that reviewer for it.

7. **Vote.** Put the judgments of all the reviewers together, without a change, and pass them to `report`:

   ```bash
   python3 <plugin>/scripts/grade.py report <<'JSON'
   {"rules": [], "before": [], "design": [], "contradictions": [{"rules": ["SHOP-1", "SHOP-5"], "about": "the columns of the CSV"}]}
   JSON
   ```

   `contradictions` has the rules that you found in step 3 and 4. Leave the list empty if there are none.

   Repeat the `--name` that you gave to `prepare`. The script checks that each rule has a judgment and a proof, counts the vote, and saves the result.

8. **Result.** Show it, as the next section says, and stop.

## The result

Write it in the language of the chat. It contains only what the reviewers and the scripts found. Add no defect of your own, because the vote would no longer say what the review is about. The result always reports both checks:

1. **The rules.** The shared rules that the branch adds, changes, or deletes. For each changed or deleted one, say if the code breaks its earlier text and if its reason still holds, with the proofs. A shared rule that the branch suspends for everyone counts as deleted. A changed or deleted rule stays outside the vote. Add the rules that contradict each other, the numbers that two rules share, and the shared rules that the personal level suspends or changes.
2. **The code.** The vote, then each rule with its code, its judgment, and its proof. Then the points of the design that the code does not follow, outside the vote.

If a reviewer proved that the thing a rule talks about no longer exists, propose to delete that rule, and name the commit.

A violated rule is a warning. The user decides.

### On your own branch

End the message with these questions, and stop:

- For each violated rule: correct the code, correct the design, or change the rule?
- If the design has rules in `rules/`: which ones to keep? List them all. Propose to keep at most one, the most important among those that a later pull request can break, in the usual level that `rules.py setup` prints, or in the level that the `README.md` of the design names for it. The others end with the design.

If you passed a rule with `--last-step`, name it as what is left to do.

### On the pull request of someone else

The result stays in the chat. Write a comment on the pull request only if the user asks, or if the settings say `Comment: on`. The text is the one of `pull-request.md`, in the language of the pull request, with the first line as it is. If you already wrote a comment that starts with that line, update it: find it with `gh api repos/{owner}/{repo}/issues/42/comments`.

## After the answer

1. Correct what the user chose, and commit.
2. Run `prepare` again with the same options, and add `--only` with the rules that were violated. If the user changed or suspended a rule, its earlier text also needs a judgment: `--only` gives both texts to the reviewer. Start the new reviewers. For the other rules, take the judgments in `result.json`, next to the materials, and pass all of them to `report`. A new `/df:df-grade` reviews all the rules instead.
3. Move the rules to keep: `rules.py move <rule> --from design --to <level>`. The shared ones go in a commit of their own, before the one that removes the design directory.
4. Remove the design directory and commit. Then check the last step with `git ls-files <design directory>`.
5. When you open the pull request, put the text of `pull-request.md` in its description, in the language of the project. It has the vote, and the rules that are still violated or not verifiable.

The description and the comments contain only text of the shared level. A personal rule appears there with its code and its judgment, without its text and its reason. `pull-request.md` respects this, so do not add to it from the chat.

## The first review on this machine

If the repository has the review on, but the home of the user has no settings for this project, send this message and wait for the answer. Start no reviewer before it.

> This project checks each pull request against its rules. The check runs on your machine and counts toward the limits of your plan.
>
> Which model should do it? I suggest `<model>`, because `<reason in a few words>`.
>
> If you prefer not to run these checks on this machine, answer "no". Nothing changes for the rest of the team.

| Answer | What you do |
|---|---|
| A model, or "ok" | Save the model in the settings of the project, and start the review |
| "No" | Save `Review: off` in the same file, and stop. Say that `/df:df-rules-setup` turns the review on again |

End your reply with the path of the file that you wrote.

If the settings exist, but have no model for this harness, ask only which model to use.

Translate the message into the language of the user. The model to suggest is `opus` in Claude Code, and the default model in Grok Build. Save the answer with `rules.py setup --personal "Review: on" "Model-claude-code: opus"`, or `Model-grok-build` in Grok Build.

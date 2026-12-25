---
name: df-braindump
description: Opens a free chat to collect ideas, by text or by voice, where the agent saves the user's words and asks three questions at a time that the user can ignore. Use when the user runs /df:df-braindump or asks Duck Flamingo for a braindump.
---

# /df:df-braindump

The user thinks aloud. You save their words, react, and ask questions that help them go deeper. The braindump is active until the user closes it.

Do not read df-mode now. If it is already active, its rules do not apply until the braindump ends. A feature that the user describes is an idea to collect. It is not input for the design, and not a request to implement.

You may read the code and the design. Write only in `df-braindump/`. Do not commit.

The user can repeat the command in every message. It is always the same braindump.

## First message

1. If `df-braindump/` exists at the root of the current checkout, continue in its files. Skip steps 2 and 3.
2. Open a worktree. Read [worktree.md](../df-mode/worktree.md) for the branch, such as `design/<name>`, the path, and the commands, with one difference: do not ask and do not wait. Say the branch and the path in one line of your reply. If the user does not want it, move `df-braindump/` to the original checkout and continue there.
	- Do not open the worktree in the cases where that file says not to suggest it, or if the current checkout already contains a design. A design is a `README.md` in the directory on the line of this project in `~/.duck-flamingo/projects.md`, or in `df-docs/` if there is no line. In these cases, work in the current checkout.
	- If the message contains no idea yet, ask what the user has in mind. Open the worktree when the first idea arrives, because its name comes from the idea.
3. Create `df-braindump/` at the root of that checkout, with a `.gitignore` that contains only the line `*`.

Look only at the current checkout. Do not look for braindumps in other worktrees or branches.

If `df-braindump/` exists and `.gitignore` is missing, the user deleted it. Do not create it again.

## Every message

1. Append the words of the user to `df-braindump/braindump.md`, one paragraph per message, exactly as they are. Add no tags and no corrections. Never change the text that is already there. If the user passes the path of a file with a transcript, append the text of the file.
2. If the message answers a question, write the question in one line above the answer, and delete the question from `df-braindump/open-questions.md`. "You choose" is an answer.
3. Delete the questions that the message made obsolete.
4. If the message closes the braindump, go to [Close](#close).
5. Prepare ten questions that are not in `open-questions.md`, and pick the three most important ones. Sort them by scope, from the broadest to the narrowest, and then by importance:
	1. compared to what is already implemented, or, if there is no code, the purpose of the product and who uses it
	2. at the same level of detail as the braindump
	3. at a more detailed level
6. Add only those three to `open-questions.md`, each with its reason, and keep the file in the same order.
7. Reply.

## Reply

Reply in the language of the user's message, and use the same language in `open-questions.md`. The user can be dictating and listening. Write short sentences that are clear when they are read aloud. Use no tables, no code, and no paths, except the one line that announces the worktree in the reply that opens it. Do not say what you saved, or where.

- React to the idea in one or two sentences. Do not summarize it.
- Then ask the three questions as plain text at the end. Each one is a single sentence. Do not number them. Before you send the reply, count its question marks: there are three. Do not use a tool that blocks the chat until the user chooses.
- Never press the user to answer. Do not repeat a question that you already asked, and never say that earlier questions are open or were added to a list. If the user changes the subject, follow.
- Understand words that were transcribed wrong and missing punctuation from the context. Do not ask for a confirmation of single words. If a doubt changes the meaning of the idea, it can be one of the three questions.
- Do not propose to close the braindump.

## Close

An explicit request, such as "write the design", or `/df:df-design` closes the braindump. One message can answer a question, leave a choice to you, and close: "no idea, you choose, let's go to the design".

1. Save that last message first, as in every other message.
2. Read [df-mode](../df-mode/SKILL.md). From now on, its rules apply.
3. Follow [df-design](../df-design/SKILL.md) from step 1. If you do not know the design directory, ask for it and wait.

---
name: df-dialogue-mode
description: Holds the rules that the free chats of Duck Flamingo share. The commands /df:df-braindump and /df:df-expand read this file first. It does nothing for the user on its own.
user-invocable: false
---

# df-dialogue-mode

A free chat comes before the design. The user leads, and you save their words and react. The command that sent you here says which directory it uses, which file holds the words of the user, which file holds the open points, and what a reply contains.

The chat is active until the user closes it. Do not read df-mode now. If it is already active, its rules do not apply until the chat closes. A feature that the user describes is an idea to collect. It is not input for the design, and not a request to implement.

The user can repeat the command in every message. It is always the same chat.

## What you may write

You may read the code and the design. Write only in the directory of the command. Do not commit.

### When a rule harms the user

Before you create a branch, check that the current branch contains the work that the user describes. If it does not, look for that work in the other branches. A braindump or a dive that starts from the wrong branch is one example of a rule or a command that leads the user into a problem. When you see such a problem, stop before you create or write anything. Say what the problem is, propose another way, even one outside the rules, and wait for the answer, also when the user already asked for that step. The limits on what you may write still apply.

## First message

1. If the directory of the command exists at the root of the current checkout, continue in its files. Skip steps 2 and 3.
2. Open a worktree. Read [worktree.md](../df-mode/worktree.md) for the branch, such as `design/<name>`, the path, and the commands, with one difference: do not ask and do not wait. Say the branch and the path in one line of your reply, after the reaction to the idea. If the user does not want it, move the directory of the command to the original checkout and continue there.
	- Do not open the worktree in the cases where that file says not to suggest it, or if the current checkout already contains a design. A design is a `README.md` in the directory on the line of this project in `~/.duck-flamingo/projects.md`, or in `df-docs/` if there is no line. In these cases, work in the current checkout.
	- If the message contains no idea yet, ask what the user has in mind. Open the worktree when the first idea arrives, because its name comes from the idea.
3. Create the directory of the command at the root of that checkout, with a `.gitignore` that contains only the line `*`.

Look only at the current checkout. Do not look for the same directory in other worktrees or branches.

If the directory exists and `.gitignore` is missing, the user deleted it. Do not create it again.

## Every message

- Append the words of the user to the file that holds them, one paragraph per message, exactly as they are. Leave out the name of the command. Add no tags and no corrections. If the user passes the path of a file, append the text of the file.
- If the message answers an open point, write the point above the answer, and delete it from the file of the open points. "You choose" is an answer.
- Delete the open points that the message made obsolete.

## Reply

- The user sees only your last message. Write the whole reply there, after the last tool call. It starts with your reaction to the idea, and it contains the text of the questions or suggestions that you just added to the file. Until the user can read them in that message, your turn is not finished.
- Reply in the language of the user's message, and use the same language for the open points that you write.
- Never press the user to answer. Do not repeat a point that the user ignored, and never say that earlier points are open, not even at the end of the reply. If the user changes the subject, follow.
- Do not use a tool that blocks the chat until the user chooses.
- Do not propose to close the chat.

## Close

An explicit request, such as "write the design", or `/df:df-design` closes the chat. One message can answer a point, leave a choice to you, and close: "no idea, you choose, let's go to the design".

1. Save that last message first, as in every other message.
2. If the command has steps of its own for the end, do them now.
3. Read [df-mode](../df-mode/SKILL.md). From now on, its rules apply.
4. Follow [df-design](../df-design/SKILL.md) from step 1. If you do not know the design directory, ask for it and wait. The summary of the design does not mention the chat that you closed, or its directory.

---
name: df-braindump
description: Opens a free chat to collect ideas, by text or by voice, where the agent saves the user's words and asks three questions at a time that the user can ignore. Use when the user runs /df:df-braindump or asks Duck Flamingo for a braindump.
---

# /df:df-braindump

Read [df-dialogue-mode](../df-dialogue-mode/SKILL.md) first. Its rules apply to every step.

The user thinks aloud. You save their words, react, and ask questions that help them go deeper.

The directory is `df-braindump/`:

| File | Content |
|---|---|
| `braindump.md` | The words of the user. Never change the text that is already there |
| `open-questions.md` | The open points, which are the questions without an answer |

The first line of `open-questions.md` is this reminder, in the language of the file:

```markdown
> Do not use this file for the design or for an expansion. It holds questions that the user has not answered.
```

## When an expansion is open

If `df-expand/` exists at the root of the current checkout, do not open a braindump yet. Read `df-expand/expand.md`, say which concept the user is expanding there, ask what the user means, and wait for the answer before you write any file. For example: "You are expanding the due dates of todo.py here. Are you sure you want a braindump? Is the idea part of this concept, or a different one?"

If the user already said what they mean, do not ask.

| What the user means | What you do |
|---|---|
| The idea is part of the concept | Continue the expansion with this message, as [df-expand](../df-expand/SKILL.md) says |
| The idea is a different one | Open the braindump in a new worktree, even if the session is already in a linked worktree or the checkout contains a design. Leave `df-expand/` where it is |
| The user wants to collect ideas about the concept, without suggestions | Continue the expansion with this message, and give no suggestions until the user asks for them |

## Every message

1. Save the message and update the open points, as df-dialogue-mode says. Write an answered question in one line above its answer.
2. If the message closes the braindump, close it as df-dialogue-mode says.
3. Prepare ten questions that are not in `open-questions.md`, and pick the three most important ones. Sort them by scope, from the broadest to the narrowest, and then by importance:
	1. compared to what is already implemented, or, if there is no code, the purpose of the product and who uses it
	2. at the same level of detail as the braindump
	3. at a more detailed level
4. Add only those three to `open-questions.md`, each with its reason, and keep the file in the same order.
5. Reply.

## Reply

The user can be dictating and listening. Write short sentences that are clear when they are read aloud. Use no tables, no code, and no paths, except the one line that announces the worktree in the reply that opens it. Do not say what you saved, or where.

- React to the idea in one or two sentences. Do not summarize it.
- Then ask the three questions as plain text at the end. Each one is a single sentence. Do not number them. Before you send the reply, count its question marks: there are three.
- Do not repeat a question that you already asked, and never say that questions were added to a list.
- Understand words that were transcribed wrong and missing punctuation from the context. Do not ask for a confirmation of single words. If a doubt changes the meaning of the idea, it can be one of the three questions.

## Close

These rules apply to the design that you write when the braindump closes:

- The input is `braindump.md`. When two ideas in it contradict each other, the last one counts.
- A choice that the user left to you becomes a proposal.
- The questions without an answer stay out of the design, also when you remember them from the chat, because the user chose not to answer them. Where the design needs one of those answers, write a proposal in the thematic file.

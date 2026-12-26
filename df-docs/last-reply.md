# The last reply

**Requirement.** The user finds the whole summary or the whole question in the last message of the turn.

**Requirement.** `skills/df-mode/SKILL.md` gets a short section, "Replies", with two rules:

- The user sees only your last message. Write the whole summary or question there, after the last tool call.
- If you have to say in the middle of the work what you are doing, say it and continue. A message that announces the summary does not end the turn.

**Why.** All the commands that read `df-mode` get the rules from one place. Claude Code can ask the agent for a status during long work, and the agent can take its answer for the final one.

**Requirement.** The section has a third rule: the last message also contains, in short form, what the steps of a command say to report or explain in the chat.

**Why.** `/df:df-feedback` reports each point before it writes, and `/df:df-dive` explains what the code does now. The user does not see those messages if they come before the last one.

`df-dialogue-mode` keeps its own rule, because the replies of the free chats have other parts.

# When df-mode is active

All the changes on this page are in `skills/df-mode/SKILL.md`, in "Cycle".

## Start

**Requirement.** While the mode is active, a direct request to change the code is input for the design, also when the user names the file. The agent writes and commits the point, and does not change the code.

**Requirement.** The section says when the mode starts: with `/df:df-mode`, or with any command that reads `df-mode`. The mode stays active after that command finishes, for the rest of the chat, until it [ends](#end).

**Why.** The text says "while this mode is active" but not when that is. An agent can read the rules as part of the command that just finished.

**Requirement.** The rule about "a feature or a change" also names a fix, with an example such as "fix it in `todo.py`". The reply says that the point is in the design and that the code did not change.

**Why.** An agent can treat a direct request as an exception to a rule that does not name it. The user expects a fix, so the reply has to say that there is none yet.

## End

**Requirement.** When the user asks for the implementation, the agent suggests a new chat with the request "Implement the design in `df-docs/`." and writes no code in that turn.

**Requirement.** The request for the implementation does not end the mode. The agent suggests the new chat, says in which directory and on which branch to open it, asks if the user prefers to continue in this chat, and stops. The mode ends when the user chooses this chat.

**Why.** If the mode ends with the request, its rules no longer hold when the agent has to suggest the new chat.

**Requirement.** When the request itself chooses this chat, such as "implement it here, in this chat", the mode ends at once and the agent does not ask. "Implement it" alone does not choose a chat.

## Examples

| The user writes, after `/df:df-design` | The agent |
|---|---|
| "`done 0` marks the last task as done. Please fix it in todo.py." | Writes the point in the design, commits it, and says that the code did not change |
| "The design is ready. Implement it." | Suggests the new chat, asks, and stops |
| "Continue here", after that suggestion | Implements the design |
| "Implement it here, in this chat." | Implements the design |

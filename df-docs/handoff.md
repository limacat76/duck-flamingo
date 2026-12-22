# /duck-flamingo:handoff

**Requirement.** Handoff takes a topic out of the design. The topic is usually a feature the user asked for. It can also be a problem the agent found.

**Why.** The user may not have the time or the resources to handle the topic now, or to explain why. Handoff assumes that the user knows the context.

## Steps

1. Ask where to put the file. Propose `/df-handoff/handoff-<feature>.md`, and accept any other directory.
2. Write all the requirements of the topic in that file.
3. Remove the topic from the design documents, open questions included.
4. Commit.

DAVIDE: yes, let's document in README.md or usage.md about the /df-handoff directory

**Requirement.** The agent asks for the location before it changes any file.

**Requirement.** The handoff file focuses on the Why and the What. It gives the How in broad terms, because the code will have changed when someone resumes the topic.

**Proposal.** If the user did not give a Why, nothing is added to the file. The agent does not ask for it and does not invent it.

DAVIDE: see my change

## After the handoff

**Requirement.** The agent does not come back to a topic that was handed off, and asks no more questions about it.

## Example: a possible bug

The agent, after making an analysis reports: "Our test cases do not see that method `x()` throws a null pointer exception when the configuration is missing."

The user runs `/duck-flamingo:handoff`. The bug is out of the current merge request and will be handled in another one. The agent writes the handoff file and continues with the rest of the design.

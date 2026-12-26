# Code, Documentation and Examples in English

Even if the developer is using another language for discussing the design with you, please use English as the official language for implemented code, skills text, documentation and examples, unless it serves to clarify intent.

Ask yourself: 
- an international user that mainly speaks English would find this example confusing?
- this directive could lead an agent to believe this function should work only in Italian?

## Proper use of other languages

```
A call that specifies elements, such as `good morning, fammi un elefante in piscina`, is an override. The user may write in any language. Read the call yourself and map each specified element to a type. `type: value` maps to that type, also when the user names the type in their language, such as `stile: anime` or `风格：水墨画`.
```
Good because it's a specification in the skill body.

Also please consider Tests and Evals good candidates where localization is needed.

## Bad use of other languages

```
For example, if you saved `carlino con l'aria smarrita`, you can ask for it like this:

Describe what you want in plain words. the agent chooses the type, tells you the value, and asks first when the type or wording is unclear.
`good morning, dammi qualcosa a tema carlino`
```
Bad because it's an example directly in Italian, make it in english first and maybe show the italian usage later.

```
description: Shows you the ideas you saved for your good-morning videos. Use when the user runs /list-elements or asks, in any language, to see their elements or one type, such as "prendimi tutte le atmosphere".
```
Bad because it's the skill frontmatter.

# When you refine the design in df-mode

Read [docs/architecture/FOUNDATION.md](docs/architecture/FOUNDATION.md) first. It explains the ideas behind the skills.

When a design changes the behavior of a skill, add this sentence to the implementer section of `df-docs/README.md`: "Eval sessions are the exception: follow `docs/architecture/EVALS.md`, which says when to stop and ask."

# After you change a skill

1. Run `python3 -m unittest discover -s tests`. It checks that the text repeated in two skills is the same, and that the eval checks work.
2. If the behavior of the skill changes, read [docs/architecture/EVALS.md](docs/architecture/EVALS.md) before you edit the skill or start a session. It says which evals to run, how much they can cost, and when to stop and ask the user. These rules apply even when a design or a mode tells you not to ask.

# Domande aperte

## 1. Quanto possono costare le eval di questo branch?

Le skill nuove o cambiate sono nove. A circa 1,30 dollari per skill, secondo `docs/architecture/EVALS.md`, un round completo costa circa 11,70 dollari. Il budget è di 5 dollari per branch. I casi di `df-grade` avviano anche il revisore, quindi possono costare di più.

**Proposta.** Alza il budget di questo branch a 16 dollari, che coprono un round completo di nove skill e un secondo round per tre skill.

La stima può essere troppo alta, quindi va rifatta verso la fine del design, prima di decidere.

## 2. Questo repository attiva la revisione, e con quali regole?

Due regole sulle lingue valgono per ogni pull request di Duck Flamingo, anche dopo la rimozione di `df-docs/`. Il repository può essere il primo progetto a usare la revisione.

**Requisito.** Sì, alla fine dell'implementazione, nel livello condiviso e con il prefisso `DF`. La prima regola è quella su `df-docs/`. Le altre due sono in inglese, come i documenti del repository.

`DF-2-english-skills-scripts.md`:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: skills and scripts in `plugins/` must be in English. Another language appears only where it clarifies what a user can write, such as the translations of a tag.
Reason: an international user who mainly speaks English would find the text confusing.
Check: in the files of `plugins/` that the diff changes, look for text in another language. For each one, say what it clarifies.
```

`DF-3-any-language-parameters-free-text.md`:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: every skill in `plugins/` accepts any language. The skill translates the name of a parameter to the one it knows, such as `disattiva` to `deactivate`, and leaves free text as the user wrote it.
Reason: a Hungarian or an Indian must be able to use the skill too.
Check: in the scripts that the diff changes, look for lists of words of some languages, and for comparisons with text that the user wrote. In the skills that the diff changes, look for a parameter that works only with its English name.
```

**Perché.** I test unitari controllano gli script di oggi. Le regole controllano anche uno script o una skill che arriva dopo.

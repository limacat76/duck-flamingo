# La riga delle dive

Le regole di questa pagina vanno in `skills/df-dive/SKILL.md`.

**Requisito.** `/df:df-dive` scrive le regole con cui torna il codice di una dive. Queste regole si aggiungono a quelle di `/df:df-design` o le sostituiscono. Il `README.md` principale non parla delle dive.

**Perché.** Chi implementa può non sapere che cos'è una dive. Le skill di Duck Flamingo lo sanno.

**Requisito.** Il codice di una dive resta sul branch della dive, e la pull request si apre solo dal branch del design:

| | Design principale | Dive |
|---|---|---|
| Esempio di branch | `feat/skate-park` | `design/how-the-skate-rolls`, che parte da `feat/skate-park` |
| Dove torna il codice | `feat/skate-park` | `design/how-the-skate-rolls` |
| Che cosa succede dopo | Si apre la pull request | L'utente esegue `/df:df-float`, che fa il merge in `feat/skate-park` |
| `df-docs/` | Si rimuove prima della pull request | Resta, perché `/df:df-float` usa i file della dive |
| Dove sta la regola | Nel `README.md` principale, scritta da `/df:df-design` | Nel `README.md` della dive, scritta da `/df:df-dive` |

**Perché.** Il `README.md` principale dice di riportare il codice sul branch del design e di aprire la pull request. Senza una regola della dive, chi implementa salterebbe `/df:df-float`.

**Requisito.** La regola sta nella riga `Branch` della dive, dopo i due branch. La parola `Branch` resta in inglese, e il resto è nella lingua dei documenti:

```text
Branch: `design/how-the-skate-rolls`, from `feat/skate-park`. The code stays on this branch, without a pull request: `/df:df-float` merges it.
```

**Perché.** `/df:df-float` cancella già la riga `Branch`, quindi non cambia. In tre sessioni di Sonnet su tre questa riga ha prevalso su quella del `README.md` principale: il codice è rimasto sul branch della dive, senza push e senza pull request.

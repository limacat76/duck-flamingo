# Suggerimento della review

**Requisito.** L'agente suggerisce `/df:review` quando valgono entrambe le condizioni:

- non ci sono più [punti aperti](#punti-aperti)
- il design ha almeno quattro file tematici, cioè senza contare `README.md` e `open-questions.md`

**Perché.** `open-questions.md` c'è in ogni design e non dice quanto è grande la change.

**Requisito.** È un suggerimento, non un obbligo. L'agente non avvia la review da solo.

**Requisito.** Il suggerimento è l'ultima riga del riepilogo che chiude `/df:design`. L'agente non aspetta una risposta. La regola va in `skills/design/SKILL.md`, dopo la frase sul riepilogo finale. Vale anche per `/df:feedback`, che segue i passi di design.

**Requisito.** Il testo è una frase sola, nella lingua della chat. L'esempio nella skill è in inglese:

```text
There are no open points and the design has 5 files: if you want, `/df:review` looks for gaps and contradictions before the implementation.
```

**Requisito.** L'agente non ripete il suggerimento se in questa chat la review è già stata fatta e da allora non è cambiato nessun requisito.

**Requisito.** La sezione su `/df:review` in `docs/usage.md` dice in una frase quando compare il suggerimento e che si può ignorare.

## Punti aperti

**Requisito.** Un punto aperto è una domanda in `open-questions.md` oppure una proposta non confermata in un file tematico.

**Requisito.** Il riepilogo finale di `/df:design` elenca tutti i punti aperti: le domande e le proposte da confermare. In `skills/design/SKILL.md` la frase sul riepilogo cambia di conseguenza, e `skills/duck-flamingo-mode/SKILL.md` contiene la definizione di punto aperto.

Secondo te è meglio specificare "le domande in open-questions.md e le proposte negli altri file"?

**Perché.** Una proposta non confermata blocca il suggerimento, quindi l'utente deve vederla nel riepilogo.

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

**Requisito.** I punti aperti sono le domande in `open-questions.md` e le proposte non confermate negli altri file. La proposta sotto una domanda fa parte della domanda e non conta a parte. Questa definizione sta in `skills/duck-flamingo-mode/SKILL.md`.

**Requisito.** Il riepilogo finale di `/df:design` elenca tutti i punti aperti. La frase sul riepilogo in `skills/design/SKILL.md` cambia di conseguenza e non ripete la definizione.

**Perché.** Una proposta non confermata blocca il suggerimento, quindi l'utente deve vederla nel riepilogo.

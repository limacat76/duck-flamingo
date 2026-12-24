# Suggerimento della review

**Requisito.** L'agente suggerisce `/df:review` quando valgono entrambe le condizioni:

- non ci sono più punti aperti
- il design ha più di tre file, senza contare `README.md`

**Requisito.** È un suggerimento, non un obbligo. L'agente non avvia la review da solo.

**Requisito.** Anche `open-questions.md` resta fuori dal conteggio. Contano solo i file tematici, quindi il suggerimento compare da quattro file tematici in su.

**Perché.** `open-questions.md` c'è in ogni design e non dice quanto è grande la change.

**Requisito.** Il suggerimento è l'ultima riga del riepilogo che chiude `/df:design`. L'agente non aspetta una risposta. La regola va in `skills/design/SKILL.md`, dopo la frase sul riepilogo finale. Vale anche per `/df:feedback`, che segue i passi di design.

**Requisito.** Il testo è una frase sola, nella lingua della chat, per esempio:

```text
Non ci sono domande aperte e il design ha 5 file: se vuoi, `/df:review` cerca lacune e contraddizioni prima dell'implementazione.
```

Riscrivi l'esempio di requisito in inglese.

**Requisito.** L'agente non ripete il suggerimento se in questa chat la review è già stata fatta e da allora non è cambiato nessun requisito.

**Requisito.** La sezione su `/df:review` in `docs/usage.md` dice in una frase quando compare il suggerimento e che si può ignorare.

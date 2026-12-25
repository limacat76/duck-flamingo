# `/df:df-float`

**Requisito.** Una nuova skill, `skills/df-float/SKILL.md`, chiude un [dive](dive.md) completato. Riporta il branch del dive sul branch di origine con un merge "lezione imparata".

**Perché.** Il nome viene dall'anatra, che dopo il tuffo torna a galla.

**Requisito.** Se sul branch del dive c'è un'implementazione, il merge la mantiene.

**Requisito.** Alla fine l'agente consiglia di chiamare `/df:df-review` e di implementare in un agente fresco.

**Requisito.** Il consiglio c'è sempre, anche quando mancano le condizioni che `df-design` usa per suggerire la review. Dice anche in quale directory e su quale branch aprire la chat nuova.

## Passi

**Requisito.** Il dive è completato quando l'utente chiama il comando. L'agente fa questi passi:

1. Trova il dive attivo e il branch di origine nella riga `Branch`. Se non trova un dive attivo, lo dice e si ferma.
2. Se ci sono modifiche senza commit nella directory di design, segue la regola di `df-mode` sul feedback. Se ce ne sono fuori, le elenca e si ferma.
3. Elenca i punti ancora aperti del dive. Non bloccano il ritorno e restano nei file del dive.
4. Fa il merge sul branch di origine e, nello stesso commit, toglie la riga `Branch` dal `README.md` del dive. Se il merge è annullato, il dive resta attivo.
5. Mostra il riepilogo e il consiglio finale.

## File del dive

**Requisito.** Dopo il ritorno, i file del dive restano nella loro sottodirectory, senza un'indicazione di stato. Le domande aperte dicono che cosa manca nel design, e il codice dice che cosa è implementato. La riga `Branch` indica solo i dive in corso.

**Perché.** Riscrivere i file in un altro documento può far perdere proprio il dettaglio che mancava all'agente. Uno stato scritto a mano può non corrispondere al codice.

## Merge

**Requisito.** Il merge usa `--no-ff`, così la storia mostra il dive come un'unità. Se il progetto ha un'altra convenzione, come squash o pull request, vale quella.

**Requisito.** Il messaggio è `design: lesson learned from <dive>`, nella forma che chiedono le [convenzioni git](git.md).

**Requisito.** Se il branch di origine è aperto in un altro worktree, l'agente fa il merge in quel worktree. Se lì ci sono modifiche senza commit, si ferma e lo dice.

**Requisito.** L'agente risolve i conflitti nei documenti di design. Se un conflitto tocca altri file, annulla il merge con `git merge --abort`, elenca i file e chiede all'utente come procedere.

**Perché.** In `df-mode` l'agente non scrive codice, e risolvere un conflitto nel codice è scrivere codice.

**Requisito.** L'agente non cancella il branch e il worktree del dive. Il riepilogo contiene i comandi per farlo.

**Requisito.** Dopo il ritorno da un dive dentro un altro dive, il dive attivo è quello di livello superiore.

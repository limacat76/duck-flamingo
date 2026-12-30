# La skill `/df:df-suggest`

**Requisito.** Una nuova skill, `/df-suggest`, scrive più design alternativi per la stessa richiesta. Ogni alternativa è un file in `proposals/`, dentro la directory del design.

**Requisito.** `open-questions.md` chiede all'utente di scegliere un'alternativa e lasciare le altre, oppure di mescolarne le parti.

**Requisito.** Dopo il feedback, l'agente sistema il design secondo la scelta.

## Il comando

**Requisito.** Il nome completo è `/df:df-suggest`, come per le altre skill del plugin. La avvia l'utente, oppure l'agente quando l'utente chiede più design in parole sue, come "pensa a cinque design".

**Requisito.** L'utente può dire quante alternative vuole. Senza un numero, sono tre.

**Requisito.** La skill segue `/df:df-design` in tutto il resto: input, directory, worktree, file, commit e riassunto. Funziona su un design nuovo, su un design che esiste già e sulla dive attiva.

## Che cosa scrive

**Requisito.** I punti validi per tutte le alternative stanno nei file tematici. Un file di `proposals/` contiene solo ciò che distingue la sua alternativa.

**Requisito.** Due alternative differiscono in almeno una scelta che l'utente nota quando usa il prodotto.

**Requisito.** Il nome del file ha un numero e il contenuto, per esempio `2-regole-nel-progetto.md`. Il file contiene, in quest'ordine:

1. Il promemoria: "Non implementare questo file. È un'alternativa, e la scelta è in `open-questions.md`."
2. L'idea in una o due frasi.
3. Le scelte, con il tag Proposta.
4. Una sezione per ogni scenario che l'utente ha nominato.
5. I limiti.

**Requisito.** La scelta fra le alternative è la prima domanda di `open-questions.md`. Ha una tabella che confronta le alternative sugli stessi criteri e la raccomandazione dell'agente, che può essere un misto.

**Requisito.** La scelta conta come un solo punto aperto, insieme a tutte le proposte dentro `proposals/`. I file di `proposals/` non contano come file tematici.

## Dopo la scelta

**Requisito.** `/df:df-feedback` applica la risposta, elimina `proposals/` e toglie la domanda, in un solo commit:

| Risposta | Che cosa cambia |
|---|---|
| Una sola alternativa, per esempio "la 2" | Le sue scelte diventano requisiti nei file tematici |
| Un misto, per esempio "la 3, con i livelli della 4" | Le parti scelte diventano requisiti. Se due parti si contraddicono, il contrasto diventa una domanda |
| Un'alternativa da riprendere in seguito, per esempio "la 5 in handoff" | L'agente segue `/df:df-handoff` per quell'alternativa, e applica il resto della risposta |
| Nessuna, con un motivo | Il motivo diventa un requisito, e l'agente propone un nuovo `/df:df-suggest` |

**Requisito.** Se la risposta riguarda solo una parte delle alternative, `proposals/` resta con i file ancora in gioco, e la domanda si aggiorna.

**Requisito.** Con la revisione attiva, un'alternativa lasciata diventa una [regola](regole.md#che-cosa-crea-una-regola) se il motivo dell'utente è fra quelli che creano una regola. Se la esclude a prescindere, l'agente propone la regola in `open-questions.md`.

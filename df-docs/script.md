# Gli script Python

**Requisito.** Le operazioni meccaniche sulle regole passano a due script in `plugins/df/scripts/`. La skill capisce le parole dell'utente, decide e chiede. Lo script trova i file, calcola i numeri e scrive. È la stessa divisione di Cat-Tracker e di good-morning.

**Perché.** Un numero libero, un diff o un conteggio hanno una sola risposta giusta. Uno script la dà sempre uguale, senza consumare token, e i test unitari la controllano senza sessioni di eval.

## Che cosa fa ogni script

| Comando | Che cosa fa | Chi lo usa |
|---|---|---|
| `rules.py list` | Elenca i nomi dei file delle regole del design e dei due livelli, abbina quelli con lo stesso nome e segnala i numeri doppi | `df-design` e `df-feedback` |
| `rules.py list --text` | Aggiunge all'elenco il testo intero di ogni regola | `df-grade` e `df-rules` |
| `rules.py add` | Assegna il primo numero libero e scrive il file con il testo che riceve. Un file che esiste già resta com'è, e il comando dà un errore | `df-design`, `df-feedback` e `df-rules` |
| `rules.py delete` | Elimina il file nel livello indicato | `df-rules`, `df-feedback` |
| `rules.py move` | Sposta una regola in un altro livello, senza cambiarne il testo | `df-grade` quando l'utente sceglie che cosa conservare, e `df-rules` |
| `rules.py setup` | Mostra o scrive i due file `review.md`, e trova la chiave del progetto | `df-rules-setup`, `df-grade` |
| `grade.py prepare` | Trova il branch di destinazione e l'ultimo commit che contiene il design, scrive il diff, elenca i file delle regole aggiunti, cambiati ed eliminati, estrae il testo che quelli cambiati ed eliminati hanno nel branch di destinazione, e divide fra i revisori queste regole e quelle che l'agente indica come attive | `df-grade` |
| `grade.py report` | Riceve i giudizi, controlla che ogni regola ne abbia uno con la sua prova, calcola il voto e salva l'[esito](revisione.md#dopo-una-correzione) | `df-grade` |

## Che cosa resta all'agente

**Requisito.** Restano all'agente le parti che chiedono di capire un testo:

- leggere i campi di una regola, capire se è sospesa e applicare la [precedenza](livelli.md#quale-livello-vince)
- scrivere il file che cambia o sospende una regola
- decidere se una frase dell'utente [crea una regola](regole.md#che-cosa-crea-una-regola), e scriverla
- riconoscere un conflitto fra due regole, o fra una regola e una richiesta
- dare un giudizio, con la prova, e dire se il motivo di una regola eliminata vale ancora
- proporre quale regola conservare
- scrivere i documenti del design, `proposals/` e la riga in `projects.md`

**Perché.** Il ciclo di design continua a funzionare senza Python. Python serve solo a chi attiva la revisione.

## Come sono fatti

**Requisito.** Gli script usano solo la libreria standard e chiedono Python 3.10 o successivo, come Cat-Tracker. `/df:df-rules-setup` controlla la versione prima di attivare la revisione. Se Python manca, lo dice e non cambia niente.

**Requisito.** Le skill chiamano gli script con il percorso assoluto scritto per intero, a partire dalla directory della skill: `python3 <skill>/../../scripts/rules.py list`. Il testo di una regola passa da standard input.

**Perché.** I permessi dei comandi non riconoscono un percorso dentro una variabile, e un testo con virgolette o apostrofi arriva intero.

**Requisito.** Un errore è una frase su standard error, con codice di uscita 1 e nessun file cambiato. La skill riporta quella frase all'utente.

**Requisito.** I campi di una regola, nomi e valori, li interpreta il modello, in qualsiasi lingua. Per gli script il testo di una regola è un blocco unico, che passa intero.

**Perché.** Anche un ungherese o un indiano devono poter usare la skill.

**Requisito.** Uno script legge solo tre cose: il nome del file di una regola, le righe di `review.md`, e i giudizi `pass`, `fail` e `unverifiable` che l'agente passa a `grade.py report`. Le righe di `review.md` e i giudizi hanno parole fisse in inglese, perché li scrivono uno script o l'agente. Nella chat, l'agente li dice nella lingua dell'utente. Il valore di `Rule-written-in` è testo libero, che interpreta il modello.

**Requisito.** Il nome del file di una regola è `<prefisso>-<numero>-<titolo>.md`, con un titolo di poche parole e un numero in cifre da 0 a 9. Il prefisso e il titolo sono in qualsiasi scrittura, e il prefisso è tutto ciò che precede il primo numero fra due trattini. Gli script leggono e scrivono in UTF-8, anche da standard input e su standard output.

**Requisito.** I commit, le domande e il commento sulla pull request li fa la skill.

## Controlli

**Requisito.** `tests/df/test_rules.py` e `tests/df/test_grade.py` provano gli script su repository temporanei. In `evals/config.py`, i file del plugin `df` comprendono anche `scripts`. Senza, le sessioni di eval partono con una copia del plugin che non ha gli script.

**Requisito.** I test provano `add`, `list`, `move` e `delete` su regole in ungherese e in hindi, con il prefisso e il titolo nella stessa scrittura. Due regole con lo stesso titolo restano due file, e il testo esce uguale a com'è entrato. Un test ripete la prova con `PYTHONIOENCODING=cp1252`.

**Requisito.** `docs/architecture/EVALS.md` dice che un cambiamento in `scripts/` non seleziona nessun caso, e che i casi delle skill che usano lo script si nominano con `--case`.

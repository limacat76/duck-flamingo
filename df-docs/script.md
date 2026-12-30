# Gli script Python

**Requisito.** Le operazioni meccaniche sulle regole passano a due script in `plugins/df/scripts/`. La skill capisce le parole dell'utente, decide e chiede. Lo script trova i file, calcola i numeri, controlla il formato e scrive. È la stessa divisione di Cat-Tracker e di good-morning.

**Perché.** Un numero libero, una precedenza o un conteggio hanno una sola risposta giusta. Uno script la dà sempre uguale, senza consumare token, e i test unitari la controllano senza sessioni di eval.

## Che cosa fa ogni script

| Comando | Che cosa fa | Chi lo usa |
|---|---|---|
| `rules.py list` | Legge le regole del design e dei due livelli, applica la [precedenza](livelli.md#quale-livello-vince), ed elenca le regole attive, quelle sospese, quelle cambiate nel livello personale e i numeri doppi | `df-grade`, `df-design`, `df-feedback` e i comandi delle regole |
| `rules.py add` | Assegna il primo numero libero, controlla i campi e scrive il file | `df-design`, `df-feedback` e i comandi delle regole |
| `rules.py activate`, `deactivate`, `delete` | Cambia o elimina il file nel livello indicato | I comandi delle regole, `df-feedback` |
| `rules.py move` | Sposta una regola in un altro livello, senza cambiarne il testo | `df-grade` quando l'utente sceglie che cosa conservare, e i comandi delle regole |
| `rules.py setup` | Mostra o scrive i due file `review.md`, e trova la chiave del progetto | `df-rules-setup`, `df-grade` |
| `grade.py prepare` | Trova il branch di destinazione e l'ultimo commit che contiene il design, scrive il diff, elenca le regole aggiunte, cambiate, eliminate o disattivate, e divide le regole fra i revisori | `df-grade` |
| `grade.py report` | Riceve i giudizi, controlla che ogni regola ne abbia uno con la sua prova, e calcola il voto | `df-grade` |

## Che cosa resta all'agente

**Requisito.** Restano all'agente le parti che chiedono di capire un testo:

- decidere se una frase dell'utente [crea una regola](regole.md#che-cosa-crea-una-regola), e scriverla
- riconoscere un conflitto fra due regole, o fra una regola e una richiesta
- riconoscere un [motivo riservato](livelli.md#i-motivi-riservati)
- dare un giudizio, con la prova
- proporre quale regola conservare
- scrivere i documenti del design, `proposals/` e la riga in `projects.md`

**Perché.** Il ciclo di design continua a funzionare senza Python. Python serve solo a chi attiva la revisione.

## Come sono fatti

**Requisito.** Gli script usano solo la libreria standard e chiedono Python 3.10 o successivo, come Cat-Tracker. `/df:df-rules-setup` controlla la versione prima di attivare la revisione. Se Python manca, lo dice e non cambia niente.

**Requisito.** Le skill chiamano gli script con il percorso assoluto scritto per intero, a partire dalla directory della skill: `python3 <skill>/../../scripts/rules.py list`. Il testo di una regola passa da standard input.

**Perché.** I permessi dei comandi non riconoscono un percorso dentro una variabile, e un testo con virgolette o apostrofi arriva intero.

**Requisito.** Un errore è una frase su standard error, con codice di uscita 1 e nessun file cambiato. La skill riporta quella frase all'utente.

**Proposta.** Gli script riconoscono i nomi dei campi di una regola in inglese, italiano, cinese e giapponese. In un'altra lingua, i nomi dei campi sono in inglese e il contenuto è nella lingua del design. Le righe di `review.md` sono sempre in inglese.

No, i nomi dei campi sono interpretati dalla LLM perché se arriva un ungherese o un indiano devono poter utilizzare la skill. Ecco, questa sarebbe una buona regola e anche un caso di test, valutalo pure per affinare il modello. Abbiamo anche rimosso in good-morning l'interpretazione del testo.

**Proposta.** I commit, le domande e il commento sulla pull request li fa la skill.

## Controlli

**Requisito.** `tests/df/test_rules.py` e `tests/df/test_grade.py` provano gli script su repository temporanei. In `evals/config.py`, i file del plugin `df` comprendono anche `scripts`. Senza, le sessioni di eval partono con una copia del plugin che non ha gli script.

# `/df:df-dive`

**Requisito.** Una nuova skill, `skills/df-dive/SKILL.md`, apre uno spazio per parlare di un sotto-design. Il sotto-design specifica meglio una parte che l'agente non ha capito.

**Perché.** Un design implementato in parte può dare un risultato non soddisfacente, perché l'agente ripete lo stesso errore. Per esempio, mette le rampe a 90° rispetto ai railing, invece di una rampa che porta al railing e permette allo skater di grindarci sopra.

## Directory

**Requisito.** Un dive è una sottodirectory della directory di design, con il nome della sottofunzionalità: `df-docs/how-the-skate-rolls/`.

**Requisito.** Una directory di design può contenere più dive, e ogni dive può contenerne altri.

**Requisito.** L'agente crea la sottodirectory con il nome che l'utente dà nel comando. Se manca, lo chiede.

**Proposta.** Quando chiede il nome, ne propone uno ricavato dalla conversazione. Se la sottodirectory esiste già, continua quel dive.

È necessario che la seconda parte sia parte del requisito? Io immagino che un utente risolva un problema alla volta col proprio agente e che una volta che ha specificato meglio il design con delle prove non torni più su how-the-skate-rolls.

**Requisito.** Un dive ha la stessa struttura del design principale: `README.md`, file tematici e `open-questions.md`. Il promemoria sulla pull request e la sezione per chi implementa stanno solo nel `README.md` principale. Il `README.md` del livello superiore ha un link al dive.

## Branch

**Requisito.** Ogni dive ha un suo branch.

**Requisito.** L'agente suggerisce il worktree come per ogni [nuovo design](nuovo-design.md), anche quando la sessione è già in un worktree. Se l'utente lo rifiuta, crea solo il branch nel checkout corrente.

**Requisito.** Il branch del dive parte dall'ultimo commit del branch corrente. L'agente lo controlla dopo la creazione.

**Perché.** Il dive ha bisogno del design e dell'implementazione parziale. Lo strumento di Claude Code per i worktree parte di default dal branch principale del remote, dove possono mancare entrambi.

**Requisito.** Se ci sono modifiche senza commit, l'agente lo dice prima di creare il branch e chiede all'utente che cosa farne. Non fa commit di codice da solo.

**Requisito.** Il `README.md` del dive contiene una riga con il branch del dive e quello di origine:

```text
Branch: `design/how-the-skate-rolls`, from `feat/skate-park`
```

**Requisito.** Il dive attivo è quello con la riga `Branch` uguale al branch corrente. `/df:df-feedback`, `/df:df-review` e `/df:df-handoff` leggono tutto il design e lavorano sul dive attivo. Senza un dive attivo, lavorano sul design principale. Se il progetto non è sotto git, lavorano sul dive che l'utente nomina.

Sì, in teoria dovrebbe essere ricavabile anche dal fatto che l'utente modifica i file nel dive.

## Conversazione

**Requisito.** I passi della skill sono:

1. Trova il design principale. Se non c'è, suggerisce `/df:df-design` e si ferma.
2. Concorda nome, worktree e branch in un solo messaggio.
3. Legge i punti del design e il codice che riguardano la parte.
4. Dice in chat che cosa fa il codice adesso e come ha capito il comportamento voluto. Se l'utente non ha detto che cosa non va, lo chiede.
5. Scrive il sotto-design con i passi di `df-design` dal 3 in poi.

**Requisito.** Per ogni malinteso, il sotto-design ha una riga in una tabella come questa:

| Comportamento corretto | Errore da evitare | Come si controlla |
|---|---|---|
| La rampa ha la stessa direzione del railing e finisce davanti al suo inizio | Rampa a 90° rispetto al railing | Lo skater sale sulla rampa, salta e atterra sul railing |

**Perché.** L'agente che implementa parte da zero: un controllo che può eseguire gli fa vedere l'errore da solo.

**Requisito.** Se il dive cambia un punto del livello superiore, l'agente corregge quel punto nello stesso commit. Il livello superiore tiene la regola generale e il link, il dive tiene il dettaglio.

**Requisito.** Durante il dive valgono le regole di `df-mode`: l'agente scrive il design e non il codice. L'utente può chiedere l'implementazione sul branch del dive, in una chat nuova.

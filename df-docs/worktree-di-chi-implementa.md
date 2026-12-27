# Il worktree di chi implementa

La sezione "README" di `skills/df-design/SKILL.md` dice che cosa contiene il `README.md` di un design. Le regole di questa pagina vanno lì.

## La forma del README

**Requisito.** Il `README.md` di un design ha queste parti, in quest'ordine, come il [`README.md` di questo design](README.md):

1. il promemoria su `df-docs/`
2. [la riga sul worktree](#la-riga)
3. una o due frasi su che cos'è il prodotto o la modifica
4. i link agli altri file, in ordine di lettura
5. la sezione per chi implementa: "When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end."
6. il link alla directory degli handoff, se c'è

## La riga

**Requisito.** Il `README.md` di un design dice in una sola riga che chi implementa può lavorare in un nuovo worktree locale, da quale branch parte, dove torna il codice e da quale branch si apre la pull request.

**Perché.** Una riga breve basta a chi implementa, come basta quella che dice di rimuovere `df-docs/`. Il worktree serve a non bloccare l'implementazione.

**Requisito.** La riga sta subito sotto il promemoria su `df-docs/`. `/df:df-design` la scrive nella lingua dei documenti, con il nome del branch corrente:

```markdown
> Remove `df-docs/` before the pull request. These documents are the working design, not the product documentation.

> You can implement this in a new local worktree that starts from `design/csv-export`. Merge the code back into `design/csv-export`, and open the pull request from there.
```

**Perché.** Con queste parole, in tre sessioni di Sonnet su tre il codice è tornato sul branch del design, `df-docs/` è stata rimossa e la pull request è partita da lì.

## Il branch del design

**Requisito.** Il worktree parte dal branch del design, il codice torna su quel branch con un merge, e la pull request si apre da lì.

**Perché.** Il branch del design può essere quello con cui il progetto chiede di consegnare il codice. Inoltre, di default Claude Code [crea i worktree dal branch principale del remoto](https://code.claude.com/docs/en/worktrees), dove `df-docs/` non c'è.

**Requisito.** `/df:df-design` corregge la riga se il branch ha cambiato nome. Quando il branch corrente è quello di una dive, lascia la riga com'è.

**Perché.** `/df:df-feedback` esegue design anche durante una dive. Il nome della dive al posto di quello del design manderebbe il codice nel posto sbagliato dopo `/df:df-float`.

## Quando scrivere la riga

**Requisito.** `/df:df-design` scrive la riga quando il design ha un branch suo. In questi casi il branch del design manca, e chi implementa segue le convenzioni del progetto:

- il design è sul branch principale del progetto
- la directory del design è fuori dal repository
- il progetto non è sotto git

**Perché.** Non c'è un branch del design da cui aprire la pull request.

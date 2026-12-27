# La sezione per chi implementa

La sezione "README" di `skills/df-design/SKILL.md` dice che cosa contiene il `README.md` di un design. Le regole di questa pagina si aggiungono lì.

## Il worktree locale

**Requisito.** La sezione per chi implementa dice che l'agente può creare liberamente un nuovo worktree con un branch locale, e lo incoraggia a farlo.

**Perché.** Così l'implementazione non si blocca.

**Requisito.** Il worktree parte dall'ultimo commit del branch del design, e l'agente non fa push del branch locale.

**Perché.** Di default Claude Code [crea i worktree dal branch principale del remoto](https://code.claude.com/docs/en/worktrees), dove `df-docs/` non c'è.

## Il ritorno sul branch del design

**Requisito.** Alla fine l'agente porta il codice sul branch del design con un `git merge` normale, esegue lì i test, rimuove la directory del design, fa push del branch del design e apre la pull request da quel branch.

**Perché.** Il branch locale è solo uno strumento di lavoro. Se il branch del design è rimasto fermo, i commit arrivano così come sono.

Inoltre per richieste di progetto il branch di design potrebbe essere quello con cui consegnare il codice.

**Requisito.** L'agente non cancella il worktree e il branch locale. Nel riepilogo finale dà il percorso e i comandi per rimuoverli.

**Perché.** Fino al merge della pull request possono servire per le correzioni.

## La riga `Design branch`

**Requisito.** Il `README.md` indica il nome del branch del design in una riga, come ``Design branch: `design/csv-export` ``.

**Perché.** Il branch locale contiene una copia degli stessi documenti, quindi dal nuovo worktree non si capisce quale sia il branch del design.

**Proposta.** La riga è la prima della sezione per chi implementa, e le parole `Design branch` restano in inglese in ogni lingua.

**Perché.** La riga `Branch` delle dive segue già la stessa regola.

**Proposta.** `/df:df-design` corregge la riga se il branch ha cambiato nome. Quando il branch corrente è quello di una dive, lascia la riga com'è.

**Perché.** `/df:df-feedback` esegue design anche durante una dive. Il nome della dive al posto di quello del design manderebbe il codice nel posto sbagliato dopo `/df:df-float`.

## Le dive

**Proposta.** Quando l'agente implementa una dive, porta il codice sul branch che è nella riga `Branch` della dive, e non apre la pull request.

Rispiegamela.
Magari fai una tabella.

**Perché.** La sezione per chi implementa sta solo nel `README.md` principale. Senza questa regola il codice andrebbe direttamente sul branch del design principale, saltando `/df:df-float`.

**Proposta.** In questo caso l'agente lascia anche la directory del design e non fa push.

**Perché.** `/df:df-float` ha ancora bisogno dei file della dive.

## I design senza un branch proprio

**Requisito.** `/df:df-design` non scrive la riga `Design branch` né il testo sul worktree in questi casi, e chi implementa segue le convenzioni del progetto:

- il design è sul branch principale del progetto
- la directory del design è fuori dal repository
- il progetto non è sotto git

**Perché.** Non c'è un branch del design da cui aprire la pull request.

## Il testo

**Requisito.** Il paragrafo che comincia con "You can create a new worktree" ha le parole di questo blocco.

**Proposta.** Il resto del blocco ha questa forma. `/df:df-design` lo scrive nella lingua dei documenti:

```markdown
Design branch: `design/csv-export`

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

You can create a new worktree with its own local branch, and it is a good idea whenever the current checkout would block you. Start it from the last commit of the design branch, and do not push the local branch. At the end, merge the code into the design branch, run the tests there, remove the design directory, push the design branch, and open the pull request from it.

Do not delete the local worktree and its branch. In the final report, give the path and the commands to remove them: `git worktree remove <path>` and `git branch -d <branch>`.

If you implement a dive, the branch in the `Branch` line of its `README.md` takes the place of the design branch. Merge the code there, run the tests, and stop: keep the design directory, do not push, and do not open the pull request.
```

Tutto questo va nel readme?
Non è un po' troppo? Io pensavo a una riga. 

Ti spiego: poteto-mode capisce benissimo "> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto."
Inoltre chi implementa può non capire una "dive", ma le skill di df: sì, quindi il comportamento "you can" nel file README diventa nella skill di df: si scrive così.

Tanto per dire:
Sto lavorando alla discesa dei cavoli in salita, ma mi accorgo che ancora non ho trovato come modificare la gravità o il tempo, quindi faccio "/df-dive dobbiamo cambiare la fisica del mondo ma non ho capito se cambiare la freccia del tempo oppure cambiare la gravità e allora ci servono due prototipi per contrastare i risultati". Sarà df-dive che scriverà le sue regole aggiuntive per il merge back o sostituirà le regole di df-design.

Poi:
"When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end."

Rischiamo di imporre agli utenti il nostro ciclo di lavoro.

"You can create a new worktree with its own local branch, and it is a good idea whenever the current checkout would block you. Start it from the last commit of the design branch, and do not push the local branch. At the end, merge the code into the design branch, run the tests there, remove the design directory, push the design branch, and open the pull request from it."
Un po' lungo.

"Do not delete the local worktree and its branch. In the final report, give the path and the commands to remove them: `git worktree remove <path>` and `git branch -d <branch>`."

Non capisco la necessità, se il codice parte da questo worktree e branch.
Prova con sonnet che non lo faccia.

"If you implement a dive, the branch in the `Branch` line of its `README.md` takes the place of the design branch. Merge the code there, run the tests, and stop: keep the design directory, do not push, and do not open the pull request."

Questo dovrebbe essere in df-dive.
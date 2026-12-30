# Domande aperte

## 1. Con quali comandi si gestiscono le regole?

Fuori dal setup, l'utente crea, attiva, disattiva, elimina e sposta le regole. I comandi possono avere due forme:

| | Un comando solo | Un comando per operazione |
|---|---|---|
| Come si scrive | `/df:df-rules deactivate SHOP-2` | `/df:df-rules-deactivate SHOP-2`, e allo stesso modo `-create`, `-activate` e `-delete` |
| Senza argomenti | Elenca le regole dei due livelli | Ogni comando chiede quale regola |
| Skill nuove | 1 | 4 |
| Un round completo di eval | Circa 1,30 dollari | Circa 5,20 dollari |
| Nel menu dei comandi | Una voce | Quattro voci, ognuna con il nome di ciò che fa |

**Requisito.** Un comando solo, `/df:df-rules`. L'agente lo avvia anche quando l'utente lo chiede in parole sue, come "disattiva SHOP-2 per me".

**Perché.** Le operazioni lavorano sugli stessi file con le stesse domande, e ogni skill in più aggiunge la sua descrizione al contesto di ogni sessione.

## 2. Quanto possono costare le eval di questo branch?

Le skill nuove o cambiate sono nove, oppure dodici con un comando per ogni operazione sulle regole. A circa 1,30 dollari per skill, secondo `docs/architecture/EVALS.md`, un round completo costa circa 11,70 dollari, oppure 15,60. Il budget è di 5 dollari per branch. I casi di `df-grade` avviano anche il revisore, quindi possono costare di più.

**Proposta.** Alza il budget di questo branch a 16 dollari, che coprono un round completo di nove skill e un secondo round per tre skill.

La stima può essere troppo alta, quindi va rifatta verso la fine del design, prima di decidere.

## 3. Questo repository attiva la revisione?

La regola sulle lingue vale per ogni pull request di Duck Flamingo, anche dopo la rimozione di `df-docs/`. Il repository può essere il primo progetto a usare la revisione, oppure la regola può restare solo nei test.

**Proposta.** Sì, alla fine dell'implementazione, nel livello condiviso e con il prefisso `DF`. La prima regola è quella su `df-docs/`. La seconda è questa, in inglese come gli altri documenti del repository:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why not
Rule: a person who writes in any language can use every skill, with the files in their own language and script.
Reason: a Hungarian or an Indian must be able to use the skill too.
Check: create and list two rules in Hungarian and two in Hindi, also in the prefix and the title, and suspend one of them. No rule is lost, and the suspension is recognized. In the scripts, look for lists of words of some languages, and for comparisons with text that the user wrote.
```

La forma direi di sì ma questa che mi hai proposto è una eval, non una regola. Che non dico che sia sbagliata, potremmo metterla come caso di eval. Magari cerca la definizione di eval e arricchischi regole.md con la differenza.

Una regola è "Skills and scripts must be in english."
Un'altra regola potrebbe essere che le skills accettano qualsiasi lingua, ma per quanto riguarda il nome dei parametri e non il testo libero devono tradurre.

**Perché.** I test unitari controllano gli script di oggi. La regola controlla anche uno script o una skill che arriva dopo.

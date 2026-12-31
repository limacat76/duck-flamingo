# Domande aperte

## 1. Il limite degli eval

Il primo giro costa circa 6,90 $, e il limite è 8 $. Se una delle due skill fallisce, ripetere il suo giro supera il limite. Il limite sale?

**Requisito.** Sì, a 11 $, che bastano per ripetere una volta il giro di `df-handoff`. Con 8 $ chi implementa si ferma e chiede prima di ripetere un giro.

## 2. Ripartire quando il codice è sul branch principale

Il [branch principale resta com'è](ripartire-dal-design.md#il-branch-dellutente-è-quello-principale), quindi contiene ancora il codice della parte tolta. Se il branch nuovo parte da prima di quel codice, il merge non lo toglie, e in `main` restano il codice e i test abbandonati. Da dove parte il branch nuovo?

**Requisito.** Dal branch principale com'è adesso, e annulla solo i commit con il codice della parte. La skill prepara il branch con il design ripulito, e i comandi dell'utente sono questi. La riga con il commit c'è solo se serve, e mette il codice abbandonato su un altro branch:

```text
cd /Users/me/work/shop &&
git switch -c design/csv-export-2 && git add -A && git commit -m "wip: code before the handoff" &&
git switch design/csv-export &&
git revert --no-edit <commit>
```

Il codice delle altre parti resta, e `main` cambia solo con il merge.

Fai due cose, metti anche in usage.md cosa accade se qualcuno ha implementato qualcosa e poi vuole toglierlo (e perché, non dare tutte le istruzioni).
# Regole di partenza per ogni mazzo

Sono valori di partenza, non leggi. Prima di ogni analisi il supervisore le mette alla prova sul mazzo specifico. **Origine** dice quanto pesano: `utente` = richiesta esplicita, si cambia solo con il suo consenso o nel caso che lui stesso ha previsto; `euristica` = stima del supervisore, si adatta motivando.

| id | Regola | Valore | Origine | Si allenta quando | Si irrigidisce quando |
|---|---|---|---|---|---|
| pesca | Fonti di pesca vere | 8-9 | utente | il comandante o il piano pescano molto e in modo ripetuto (es. Sauron, the Dark Lord: scarti la mano e ne peschi 4 quando l'Anello ti tenta) | curva alta, tanto ramp, comandante che non dà carte |
| ramp | Accelerazione | 10-12 | euristica | curva molto bassa, comandante da 1-3 mana | comandante da 6+ o richiesta di velocità |
| terre | Terre | 34-38 | euristica | tanto ramp da 1-2 mana, curva bassa | landfall, poco ramp, tavoli con molte distruzioni di massa |
| rimozioni | Risposte a singoli permanenti o magie | 8-10 | euristica | mazzo che vince prima che servano | tavoli veloci o pieni di combo |
| sweeper | Distruzioni di massa | 2-4 | euristica | il piano è un campo largo di creature proprie | mazzo lento o con poche creature |
| chiusure | Carte che finiscono la partita | 3-6 | euristica | il comandante chiude da solo | drain o danni piccoli che logorano senza chiudere |
| protezione | Protezione del comandante o del piano | 2-4 | euristica | il mazzo funziona bene senza comandante | tutto passa dal comandante |
| piano | Carte che fanno il piano principale | 20-30 | euristica | il comandante fa il piano da solo | serve densità (tribale, soglie) |

## Cosa conta

- **pesca**: conta ciò che dà **vantaggio carte**: due o più carte nette, oppure una carta ripetuta nel tempo, anche "metti in mano". Non contano da sole: carte che si rimpiazzano soltanto, scarto-e-pesca in pari, tutor, ciclo. Il comandante non entra nel conteggio: è il motivo per abbassare il valore.
- Una carta può contare per più regole, se svolge davvero entrambi i compiti.
- Le richieste dell'utente per il singolo mazzo (es. "20 ramp") sostituiscono il valore di partenza.

## Prova di stress

Per **ogni** regola rispondi a queste domande guardando il testo del comandante e della lista:

1. **Sostituzione:** qualcosa nel mazzo fa già questo lavoro? Quante volte per giro, da che turno, a quali condizioni?
2. **Rimozione:** se il comandante viene rimosso due volte, il valore ridotto basta ancora? Se no, tieni un minimo che non dipenda da lui.
3. **Conflitto:** la regola toglie spazio a una richiesta dell'utente o a un'altra regola? Somma i posti: regole più terre devono stare in 100 carte.
4. **Metro:** come la misuro? Se il simulatore non la premia (risposte, protezione), dillo.
5. **Controesempio:** quale mazzo simile funziona con un valore molto diverso? Perché questo sarebbe diverso?

Stati possibili: `confermata`, `adattata` (nuovo valore e motivo), `sospesa` (non ha senso per questo mazzo, e perché), `da chiedere`.

## Quando chiedere all'utente

Le scelte dell'utente prevalgono sempre. Se la prova di stress va contro una sua richiesta, notificaglielo con la prova e lascia decidere lui.

Chiedi, senza decidere da solo, quando:
- vuoi allentare una regola di origine `utente` e il caso non è chiaramente quello previsto da lui;
- due richieste dell'utente si contraddicono o insieme non entrano nel mazzo;
- due valori portano a mazzi diversi per stile, non per forza (combo, lock, tavolo amichevole o competitivo);
- la prova di stress non dà una risposta netta e la scelta sposta almeno 3 carte.

Non chiedere ciò che puoi leggere sulle carte o simulare.

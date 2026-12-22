# Controllo dei tag: Muldrotha

Autore: `mtg-scryfall`. Tag controllati: impronta `20769b6b`. Testo integrale.

CONTROLLO TAG, 18 carte di mtg/tag/muldrotha.json. Testi letti con `scryfall.py card`. Per interpretare i campi ho letto anche mtg/sim.py e mtg/tags.py. Nessun file modificato. I punti sul motore vengono dalla lettura del codice, senza simulazioni di prova.

## 1. Carte corrette (restano solo approssimazioni dichiarate o limiti del motore)
Gray Merchant of Asphodel, Life // Death, Buried Alive

## 2. Errori nei tag
"CAMBIA" = cambia i risultati; "trasc." = trascurabile.

**Blastoneuron**
- CAMBIA. "When this creature enters, exile target creature card..." e "Whenever one or more cards leave your graveyard" sono due vie indipendenti. Il `why` dice "oppure", ma `needs` è un oggetto `{left:any, graveyard:smallcreature}`, cioè un AND. Serve una lista di due alternative.
- CAMBIA. L'esilio dell'ETB fa uscire una carta dal cimitero, quindi drena 1. Il tag ha solo l'hit `left:any` e l'esilio non è simulato: il drain dell'ETB manca.
- CAMBIA (in parte dichiarato). "Create a token that's a copy of it. That token gains haste": ETB della copia, attacco e morte mancano. Il `why` dichiara solo "niente recursion".

**Craterhoof Behemoth**
- CAMBIA. "When this creature enters, creatures you control..." vale solo all'ingresso. Il tag `finisher` non ha `when: cast`, quindi resta in sospeso e viene contato anche se le 4 creature arrivano turni dopo.
- CAMBIA. "Haste" è assente: nel motore Craterhoof non attacca il turno in cui entra. Non esiste un campo per la rapidità.
- CAMBIA. "X is the number of creatures you control": `play:creature: 4` non conta le pedine (gli hit non le aggiungono a `play`) e conta solo le altre carte. La soglia 4 non è nel testo né nel `why`.

**Wound Reflection**
- CAMBIA (per il conteggio `finisher`). "loses life equal to the life they lost this turn": nessun `needs`, quindi è `finisher` anche senza alcuna fonte di danno. Il danno calcolato con `double` è corretto.
- trasc. `when: next_turn`, ma l'effetto vale già alla fine del turno in cui entra.

**Archfiend of Despair**
- trasc. "At the beginning of each end step": il tag dice `next_turn`, ma raddoppia già nel turno d'ingresso.
- trasc. "Your opponents can't gain life" è assente (la vita guadagnata non è modellata).

**Jarad, Golgari Lich Lord**
- CAMBIA. "Jarad gets +1/+1 for each creature card in your graveyard": il tag mette `power: 4` fisso, la forza stampata è 2/2. Il `why` non lo dichiara.
- CAMBIA. "{1}{B}{G}, Sacrifice another creature": `finisher` chiede `mana: 7` e una creatura qualsiasi. Con Jarad già in campo bastano 3 mana. La condizione conta anche una 1/1, mentre `fling` usa solo creature con forza 8+.
- CAMBIA (minore). "Sacrifice a Swamp and a Forest: Return this card from your graveyard": nessun tag `recursion`.
- trasc. Il `why` dice "solo dal turno dopo", ma il tag `finisher` (`when: any`) può essere contato nel turno del lancio.

**Syr Konrad, the Grim**
- CAMBIA. "{1}{B}: Each player mills a card": `mill_turn: 0.5` scatta senza pagare mana e senza condizioni. Il valore 0.5 non è spiegato.
- CAMBIA. `selfmill` richiede `mana: 7`: l'attivazione costa 2 e il 7 serve solo nel turno in cui lo lanci (5 + 2).
- trasc. `finisher` con soglia 4: numero scelto dal tagger, non dal testo.

**Teval, the Balanced Scale**
- CAMBIA. "mill three cards": `mill_turn: 2`, non dichiarato.
- CAMBIA. "return a land card from your graveyard to the battlefield" si ripete a ogni attacco: `mana: 1` è accreditato una volta sola.
- CAMBIA. "Whenever one or more cards leave your graveyard": il ritorno della terra non sposta nessuna carta, quindi l'attacco di Teval non genera il proprio Zombie né attiva Blastoneuron o Konrad.

**Sidisi, Brood Tyrant**
- CAMBIA. "mill three cards": `mill_turn: 2`, non dichiarato.
- CAMBIA. "put into your graveyard from your library": `fill:creature` include anche morti dal campo (e, per la condizione `payoff`, anche gli scarti). Sidisi crea Zombie quando muore una creatura.
- CAMBIA. "Whenever Sidisi enters ... mill three": il motore esegue `mill` prima di registrare l'hit (`resolve`), quindi lo Zombie dell'ETB non viene mai creato.

**Living Death**
- CAMBIA. "then sacrifices all creatures they control": assente. Le tue creature in campo restano, si sommano a quelle rianimate e non generano trigger di morte. Il `why` non lo dichiara.
- trasc. "Each player": il ritorno delle creature avversarie è assente, e `sweeper` ha solo `opp: 90`.

**Victimize**
- CAMBIA. "Sacrifice a creature. If you do": il sacrificio non avviene. La creatura resta in campo, senza trigger di morte né ingresso nel cimitero. Il `why` lo descrive ma non dice che non è simulato.
- CAMBIA (motore). I `needs` sono giusti ma limitano solo il conteggio dei tag: `ready()` ignora le condizioni per le carte con `reanimate`, quindi rianima 2 anche senza creature da sacrificare.
- trasc. "tapped": manca `locked`, che però impedirebbe anche gli attacchi successivi, quindi è giusto non usarlo.

**Archon of Cruelty**
- CAMBIA (per il conteggio `removal`). "target opponent sacrifices a creature or planeswalker": nessun tag `removal`.
- trasc. "You draw a card" a ogni attacco: `cards_turn: 0.8`, non spiegato.

**Sheoldred, Whispering One**
- CAMBIA (per `removal`/`sweeper`). "At the beginning of each opponent's upkeep, that player sacrifices a creature": il `why` lo cita, ma non c'è nessun tag corrispondente.
- trasc. Swampwalk ignorato.

**Braids, Arisen Nightmare**
- CAMBIA. "you may sacrifice...": il sacrificio non avviene. Nessun permanente va nel cimitero (niente combustibile per Muldrotha, niente trigger). Il `why` dice "Sacrifica un altro permanente" senza avvisare.
- CAMBIA. "that player loses 2 life and you draw a card" per ogni avversario che non sacrifica: `drain: 1` e `cards_turn: 1` (fino a 2 vite e 3 carte), senza spiegare la media usata.
- trasc. L'hit drain non è limitato da `needs` né da `opp`.
- trasc. Il testo non dice "another": Braids può sacrificare se stessa, mentre `play:any` la esclude.

**Massacre Wurm**
- trasc. "Whenever a creature an opponent controls dies": simulato solo come drain 3 all'ingresso, le morti successive mancano.
- trasc. `finisher: next_turn`, ma il drain è all'ingresso. L'hit ignora `opp: 70`.

**Palantír of Orthanc**
- trasc. "If that player doesn't, you mill X": `selfmill` è accreditato subito e sempre, prima del primo end step.
- trasc. "scry 2" non è simulato.
- trasc. `draw` con `opp: 50` si tira una volta per partita, mentre il motore rifà il 50% a ogni turno.

## 3. Approssimazioni dichiarate nel `why` (non errori)
- Jarad: fling solo con forza 8+ e dal turno dopo.
- Blastoneuron: copia temporanea, nessuna recursion.
- Life // Death: solo la metà Death; la vita persa è descritta.
- Living Death: richiede 2 creature nel tuo cimitero per non lanciarla a vuoto, anche per `sweeper`.
- Archon: `drain: 1` equivale ai 3 danni su un solo avversario.
- Massacre Wurm: stima di 1,5 morti per avversario.

## 4. Limiti del motore (non risolvibili dal solo tag, ma pesano su queste carte)
- `bury` (Buried Alive) non emette l'evento `fill`: Konrad e Sidisi non si attivano. CAMBIA.
- Anche lo scarto non emette `fill`.
- Ogni carta rianimata emette un `left` separato: con Living Death, Teval e Blastoneuron si attivano una volta per creatura invece che una volta sola ("one or more"). CAMBIA.
- La docstring di sim.py dichiara non modellati i sacrifici diversi da `sac`. Questo riguarda Victimize, Living Death e Braids, elencati sopra perché il loro `why` non lo dice.

# Report: Muldrotha, the Gravetide

Lista: `mtg/liste/muldrotha-finale.txt`. Simulazioni senza avversari: servono a confrontare versioni, non a prevedere una partita reale.

## Diario
Ricostruito a posteriori dalle sessioni di lavoro: le prossime liste avranno il diario scritto fase per fase.

### 1. Input
Bracket 3 molto competitivo, 20 carte di ramp funzionanti almeno il 90% delle volte, self-mill, riuso con Muldrotha, pedine e drain dal cimitero. In seguito: niente combo infinite, più pericolosità.

### 2. Diagnosi
Lista di partenza da 125 carte, quindi da ridurre. Goal scelto: 2 ramp, 2 macina, 2 payoff. **Errore di metodo:** il goal misurava la costruzione, non la minaccia, e ha portato a tagliare quasi tutte le creature grosse. L'ha notato l'utente.

### 3. Ricerca
Scryfall ed EDHREC in parallelo su minacce, rianimazione e chiusure. Entomb esclusa perché Game Changer.

### 4. Scelta
- Primo pacchetto minacce, 11 cambi: primo turno da 20+ danni entro l'8 dal 23% al 50%.
- Contromagie e Careful Study, 3 cambi: contromagia pronta entro il turno 5 dal 2% al 19%. Velocità invariata.
- Archfiend of Despair e Gray Merchant, 2 cambi: tavolo eliminato entro il turno 10 dal 51% al 60%.

### 5. Critica
Tre revisioni cieche, nessuna obiezione bloccante. Testo integrale: `mtg/critiche/muldrotha-finale.md`.

| Obiezione dell'ultima critica | Replica |
|---|---|
| Esilio del cimitero dopo Buried Alive | Rischio accettato: è la natura del comandante. Meglio rianimare nello stesso turno |
| Il drain da solo non chiude | Corretta in parte con Archfiend e Gray Merchant. Aperta: decide l'utente se vuole altre chiusure |
| Troppo mana, poche fonti di carte | Rischio accettato: i 20 ramp sono una richiesta esplicita |
| Nessuna risposta istantanea alle magie creatura | Aperta |
| Le distruzioni di massa colpiscono anche il proprio ramp | Rischio accettato |
| Minacce costose ferme in mano | Misurata su una versione precedente: quelle partite andavano quasi come le altre (49,0% contro 49,5%) |

### 6. Verifica finale
Legale, 100 carte, 3 Game Changer su 3, nessuna combo completa tra quelle controllate su EDHREC. Terre ricontrollate da 32 a 38 dopo l'aumento del costo medio: vedi la categoria Terre.

### 7. Regole
Fase introdotta dopo la consegna della lista e applicata a posteriori. Esito: la pesca non rispetta la regola dell'utente (4 fonti vere contro 8-9). Muldrotha compensa in parte, ma non è un caso previsto dall'utente: **decisione in attesa**. Fino alla risposta il controllo del report dà FAIL, ed è voluto.

## Regole

### pesca
Valore: 8-9
Stato: da chiedere
Motivo: oggi 4 fonti vere. Careful Study è scarto-e-pesca in pari, Grim Tutor è un tutor, Satyr Wayfinder prende solo una terra: non contano. Sostituzione: con Muldrotha in gioco il cimitero fa da seconda mano (fino a una terra e una carta per tipo di permanente ogni turno), dal turno 5-6. Rimozione: se viene tolta due volte restano solo le 4 fonti, e il critico ha segnalato proprio questo.
Carte: The One Ring; Black Market Connections; Ripples of Undeath; Archon of Cruelty

### ramp
Valore: 20
Stato: adattata
Motivo: richiesta esplicita dell'utente. Costo: lascia meno posto alla pesca e, a partita avanzata, si pescano carte che danno solo mana.
Carte: Arcane Signet; Birds of Paradise; Black Market Connections; Dimir Signet; Farseek; Golgari Signet; Icetill Explorer; Lotus Cobra; Sakura-Tribe Elder; Simic Signet; Skull Prophet; Springbloom Druid; Sol Ring; Talisman of Dominance; Talisman of Resilience; Wayfarer's Bauble; Millikin; Sylvan Caryatid; Nature's Lore; Three Visits

### terre
Valore: 34
Stato: confermata
Motivo: estremo basso della fascia, per i 20 ramp quasi tutti da 1-2 mana. Misurato da 32 a 38: vedi la categoria Terre.
Carte: Clearwater Pathway; Command Tower; Darkbore Pathway; Dreamroot Cascade; Drowned Catacomb; Fabled Passage; Field of the Dead; 6 Forest; Hedge Maze; 4 Island; Morphic Pool; Overgrown Tomb; Polluted Delta; Reflecting Pool; Shifting Woodland; Shipwreck Marsh; 5 Swamp; Undercity Sewers; Underground Mortuary; Watery Grave; Woodland Cemetery; Zagoth Triome

### rimozioni
Valore: 8-10
Stato: confermata
Motivo: molte si rilanciano con Muldrotha e valgono più di una carta. Resta scoperta la risposta istantanea alle magie creatura. Il simulatore non le premia.
Carte: Glen Elendra Archmage; Haywire Mite; Seal of Primordium; Oko, Thief of Crowns; Executioner's Capsule; Cyclonic Rift; An Offer You Can't Refuse; Swan Song; Plaguecrafter

### sweeper
Valore: 5
Stato: adattata
Motivo: una in più della fascia, perché dopo una distruzione di massa questo mazzo si riprende meglio degli altri. Due (Massacre Wurm, Living Death) sono anche minacce.
Carte: The Meathook Massacre; Toxic Deluge; Pernicious Deed; Massacre Wurm; Living Death

### chiusure
Valore: 8
Stato: adattata
Motivo: più della fascia, perché i drain piccoli logorano ma non chiudono e l'utente vuole pericolosità. Quasi tutte si rianimano.
Carte: Archon of Cruelty; Sheoldred, Whispering One; Massacre Wurm; Craterhoof Behemoth; Jarad, Golgari Lich Lord; Avacyn, Angel of Horror; Archfiend of Despair; Gray Merchant of Asphodel

### protezione
Valore: 2-4
Stato: confermata
Motivo: tre carte, tutte contro magie: nessuna protegge dalle abilità né dall'esilio del cimitero via terra. Compensa in parte la possibilità di rianimare Muldrotha.
Carte: Glen Elendra Archmage; Swan Song; An Offer You Can't Refuse

### piano
Valore: 20-30
Stato: confermata
Motivo: macina, rianimazione e payoff. Basso nella fascia perché macinano anche due fonti di ramp e Muldrotha è metà del piano.
Carte: Mesmeric Orb; Perpetual Timepiece; Ripples of Undeath; Satyr Wayfinder; Stitcher's Supplier; Hedron Crab; Animate Dead; Eternal Witness; Grave Researcher // Reanimate; Living Death; Necromancy; Nyx Weaver; Buried Alive; Reanimate; Dance of the Dead; Victimize; Sidisi, Brood Tyrant; Syr Konrad, the Grim; Teval, the Balanced Scale; Blastoneuron; Dreadhound

## Ragionamento per categoria

### Terre (34)
Carte: Clearwater Pathway; Command Tower; Darkbore Pathway; Dreamroot Cascade; Drowned Catacomb; Fabled Passage; Field of the Dead; 6 Forest; Hedge Maze; 4 Island; Morphic Pool; Overgrown Tomb; Polluted Delta; Reflecting Pool; Shifting Woodland; Shipwreck Marsh; 5 Swamp; Undercity Sewers; Underground Mortuary; Watery Grave; Woodland Cemetery; Zagoth Triome
Perché questo numero: la lista originale ne aveva 35 su 124 carte, cioè 28 ogni 100. Con 34 terre e 20 ramp le fonti di mana sono 54. Quasi tutto il ramp costa 1-2 mana, quindi serve soprattutto arrivare a 2-3 terre, poi accelera lui.
Verifica: 6.000 partite per ogni valore, sulla lista attuale. Margine circa 1,2 punti.

| Terre | Muldrotha entro T6 | 20+ danni entro T8 | Tavolo eliminato entro T10 | Quarta terra saltata | Mulligan |
|---|---|---|---|---|---|
| 32 | 83,8% | 56,5% | 57,7% | 30,4% | 28,8% |
| 33 | 85,5% | 57,8% | 58,6% | 28,0% | 27,0% |
| **34** | **86,1%** | **57,8%** | **60,2%** | **26,2%** | **24,9%** |
| 35 | 87,4% | 57,1% | 58,2% | 24,5% | 23,0% |
| 36 | 88,8% | 53,8% | 54,9% | 22,4% | 21,4% |
| 37 | 90,4% | 55,0% | 56,4% | 20,5% | 19,9% |
| 38 | 90,9% | 54,4% | 53,9% | 19,6% | 18,3% |

Alternative scartate: da 36 in su Muldrotha arriva prima ma il mazzo è meno pericoloso (dipende anche dalle carte tolte: Perpetual Timepiece, Blastoneuron, Grim Tutor, Satyr Wayfinder, in quest'ordine). 35 terre e 19 ramp, o 36 e 18, valgono quanto la lista attuale ma violano la richiesta dei 20 ramp.
Confidenza: alta che la zona giusta sia 33-35; bassa che 34 sia meglio di 35, la differenza è minima. Il simulatore non distrugge artefatti e creature: contro molte distruzioni di massa 35 è più prudente.

### Ramp (20)
Carte: Arcane Signet; Birds of Paradise; Black Market Connections; Dimir Signet; Farseek; Golgari Signet; Icetill Explorer; Lotus Cobra; Sakura-Tribe Elder; Simic Signet; Skull Prophet; Springbloom Druid; Sol Ring; Talisman of Dominance; Talisman of Resilience; Wayfarer's Bauble; Millikin; Sylvan Caryatid; Nature's Lore; Three Visits
Perché questo numero: richiesta esplicita dell'utente. Preferite quelle a 1-2 mana; Millikin e Skull Prophet macinano anche.
Verifica: tutte e 20 funzionano almeno il 90% delle volte in cui sono lanciabili. Almeno un ramp entro il turno 2 nel 55% delle partite, entro il 3 nell'83%.
Alternative scartate: con 2-3 ramp in meno e altre minacce, su una versione precedente, Muldrotha rallentava e i turni pericolosi diminuivano.
Confidenza: alta sul funzionamento, media sul numero: sostituirne 1-2 con terre dà risultati equivalenti.

### Macina (6)
Carte: Mesmeric Orb; Perpetual Timepiece; Ripples of Undeath; Satyr Wayfinder; Stitcher's Supplier; Hedron Crab
Perché questo numero: macinano anche Sidisi, Teval, Dreadhound, Millikin e Skull Prophet, quindi le carte dedicate possono essere poche.
Verifica: almeno una fonte attiva entro il turno 4 nel 67% delle partite, entro il 6 nel 90%. Togliere Mesmeric Orb o Ripples costava 3-4 punti di vittorie entro il turno 10.
Alternative scartate: Altar of Dementia, perché chiede creature da sacrificare; non è stato simulato nella versione attuale.
Confidenza: alta su Orb e Ripples, media su Perpetual Timepiece, la più debole del gruppo.

### Rianimazione (10)
Carte: Animate Dead; Eternal Witness; Grave Researcher // Reanimate; Living Death; Necromancy; Nyx Weaver; Buried Alive; Reanimate; Dance of the Dead; Victimize
Perché questo numero: servono sia il bersaglio nel cimitero sia la magia. Animate Dead, Dance of the Dead e Necromancy si rilanciano con Muldrotha.
Verifica: creatura con forza 6+ entro il turno 7 da 0% a 52% con il primo pacchetto. Togliere Living Death costava 4,4 punti di vittorie entro il turno 10.
Alternative scartate: Entomb (Game Changer), Unmarked Grave (non prende le leggendarie), Dread Return (4 mana, poco giocata).
Confidenza: alta sul pacchetto, media sul numero esatto, che non è stato provato valore per valore.

### Chiusure (8)
Carte: Archon of Cruelty; Sheoldred, Whispering One; Massacre Wurm; Craterhoof Behemoth; Jarad, Golgari Lich Lord; Avacyn, Angel of Horror; Archfiend of Despair; Gray Merchant of Asphodel
Perché questo numero: abbastanza da trovarne una o rianimarla, senza riempire la mano di carte da 7-8 mana.
Verifica: 10 candidate provate allo stesso posto. Archfiend e Gray Merchant insieme: 60% di tavoli eliminati entro il turno 10, prima 51%.
Alternative scartate: The Scarab God (effetto quasi nullo), Triumph of the Hordes, Exsanguinate, Finale of Devastation (guadagni piccoli). Pathbreaker Ibex era alla pari con Archfiend: è la prima riserva.
Confidenza: media. I danni di Massacre Wurm e Jarad sono stime mie; gli attacchi non incontrano bloccanti veri.

### Payoff (5)
Carte: Sidisi, Brood Tyrant; Syr Konrad, the Grim; Teval, the Balanced Scale; Blastoneuron; Dreadhound
Perché questo numero: trasformano macina e riuso in pedine e danni, ma da soli non chiudono. Ridotti per fare posto alle chiusure.
Verifica: almeno un payoff attivo entro il turno 6 nel 46% delle partite, entro il 7 nel 66%.
Alternative scartate: Insidious Roots, Kheru Goldkeeper, Undead Hand Ninja, Tormod, Teval's Judgment: tolte perché incidevano poco sul danno. Il tema pedine ne esce indebolito.
Confidenza: media. È la categoria dove i gusti dell'utente contano di più.

### Risposte (13)
Carte: Glen Elendra Archmage; Haywire Mite; Oko, Thief of Crowns; Plaguecrafter; Seal of Primordium; Spore Frog; The Meathook Massacre; Toxic Deluge; Executioner's Capsule; Pernicious Deed; Cyclonic Rift; An Offer You Can't Refuse; Swan Song
Perché questo numero: preferiti i permanenti che Muldrotha rilancia; le due contromagie da 1 mana coprono le magie decisive.
Verifica: contromagia pronta entro il turno 5 nel 19% delle partite, entro il 7 nel 27%. Il simulatore non premia l'interazione, quindi il numero totale è un giudizio.
Alternative scartate: Counterspell (doppio blu, disponibile meno spesso), Mana Drain (Game Changer), Baleful Strix.
Confidenza: bassa sul numero: dipende dal tavolo. Mancano risposte istantanee alle magie creatura.

### Pesca e tutor (3)
Carte: The One Ring; Careful Study; Grim Tutor
Perché questo numero: Black Market Connections e Ripples, contate altrove, danno altre carte, e il cimitero fa da seconda mano.
Verifica: almeno una pescata entro il turno 6 nel 51% delle partite. Careful Study era la migliore di 8 carte da scarto, con un guadagno piccolo.
Alternative scartate: Merfolk Looter, Psychic Frog, Putrid Imp, Frantic Search.
Confidenza: bassa. Il simulatore non dà valore ai tutor e il critico considera poche le fonti di carte: è il primo punto da osservare al tavolo.
